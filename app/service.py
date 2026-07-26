from datetime import datetime, timezone
from uuid import uuid4

from app.agents import detect_sentiment, route_many
from app.config import Settings
from app.database import ConversationStore
from app.models import ChatResponse, Source
from app.retrieval import KnowledgeBase, VectorKnowledgeBase


class SupportService:
    def __init__(self, config: Settings):
        self.config = config
        self.knowledge = (
            VectorKnowledgeBase(config.knowledge_path, config.embedding_model)
            if config.retrieval_mode == "semantic"
            else KnowledgeBase(config.knowledge_path)
        )
        self.store = ConversationStore(config.database_path)
        self.client = None
        if config.openai_api_key:
            from openai import OpenAI
            kwargs = {"api_key": config.openai_api_key}
            if config.openai_base_url:
                kwargs["base_url"] = config.openai_base_url
            self.client = OpenAI(**kwargs)

    def answer(self, message: str, session_id: str | None = None, user_id: int | None = None) -> ChatResponse:
        session_id = session_id or str(uuid4())
        agents = route_many(message)
        sentiment = detect_sentiment(message)
        agent = agents[0]
        results = self.knowledge.search(message)
        history = self.store.history(session_id, limit=8)
        asks_for_human = any(term in message.lower() for term in ("human", "manager", "escalate", "complaint"))
        escalated = asks_for_human or (agent.name == "complaint" and not results) or not results

        if self.client and results:
            reply = self._llm_answer(agents, message, results, history)
        else:
            reply = self._local_answer(agents, results, escalated)

        sources = [
            Source(title=result.chunk.title, file=result.chunk.file, score=round(result.score, 3))
            for result in results
        ]
        created_at = datetime.now(timezone.utc).isoformat()
        ticket_id = None
        if escalated:
            ticket_id = self.store.create_escalation(
                session_id, user_id, f"Escalated by {', '.join(item.name for item in agents)} routing", created_at
            )
            reply += f"\n\nHuman-support ticket: {ticket_id}"
        self.store.add(session_id, "user", message, created_at, user_id=user_id)
        self.store.add(
            session_id,
            "assistant",
            reply,
            created_at,
            agent=agent.name,
            sources=[source.model_dump() for source in sources],
            user_id=user_id,
        )
        return ChatResponse(
            session_id=session_id,
            agent=agent.name,
            agents=[item.name for item in agents],
            reply=reply,
            sources=sources,
            escalated=escalated,
            ticket_id=ticket_id,
            sentiment=sentiment,
            created_at=created_at,
        )

    def _local_answer(self, agents, results, escalated):
        if not results:
            return (
                "I could not find a reliable answer in the company knowledge base. "
                + ("I have marked this conversation for human follow-up." if escalated else "Please contact support so a team member can help.")
            )
        evidence = "\n\n".join(result.chunk.text for result in results[:2])
        names = " + ".join(agent.name.title() for agent in agents)
        return f"{names} support found the following relevant information:\n\n{evidence}"

    def _llm_answer(self, agents, message, results, history):
        context = "\n\n".join(f"[{r.chunk.file}] {r.chunk.text}" for r in results)
        prior = "\n".join(f"{item['role']}: {item['content']}" for item in history[-6:])
        roles = ", ".join(agent.name for agent in agents)
        instructions = "\n".join(f"- {agent.name}: {agent.instructions}" for agent in agents)
        system = f"""You are the response aggregator for {self.config.company_name}.
The router selected these specialist agents: {roles}.
Specialist rules:
{instructions}
Answer only from the supplied context. If the context is insufficient, say so and recommend human support.
Be concise, practical, and never request passwords or payment card details. Mention source filenames naturally."""
        user = f"Conversation:\n{prior or '(new conversation)'}\n\nContext:\n{context}\n\nCustomer: {message}"
        response = self.client.chat.completions.create(
            model=self.config.openai_model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=0.1,
        )
        return response.choices[0].message.content or "I could not generate a response."
