from dataclasses import dataclass


@dataclass(frozen=True)
class Agent:
    name: str
    description: str
    instructions: str


AGENTS = {
    "billing": Agent("billing", "Payments, subscriptions, invoices and refunds", "Be precise about money and policy. Never promise an unapproved refund."),
    "technical": Agent("technical", "Login, installation, errors and account access", "Give safe, ordered troubleshooting steps. Do not request passwords."),
    "product": Agent("product", "Features, pricing, comparisons and availability", "Explain product facts without inventing unavailable features."),
    "complaint": Agent("complaint", "Dissatisfaction, complaints and human escalation", "Acknowledge the concern, stay calm, and escalate when the knowledge base cannot resolve it."),
    "faq": Agent("faq", "Policies, contact details and general questions", "Give a concise answer grounded in company information."),
}


KEYWORDS = {
    "billing": {"pay", "paid", "payment", "refund", "invoice", "charged", "charge", "subscription", "billing", "money"},
    "technical": {"login", "password", "error", "bug", "install", "broken", "locked", "access", "app", "crash", "crashes", "technical"},
    "product": {"product", "feature", "price", "pricing", "available", "compare", "plan", "premium"},
    "complaint": {"complaint", "angry", "unhappy", "terrible", "manager", "human", "escalate", "worst"},
}

NEGATIVE_WORDS = {"angry", "awful", "bad", "disappointed", "frustrated", "horrible", "terrible", "unacceptable", "unhappy", "worst"}
POSITIVE_WORDS = {"amazing", "excellent", "good", "great", "happy", "helpful", "perfect", "satisfied", "thanks", "wonderful"}


def detect_sentiment(message: str) -> str:
    words = set(__import__("re").findall(r"[a-z0-9]+", message.lower()))
    score = len(words & POSITIVE_WORDS) - len(words & NEGATIVE_WORDS)
    return "positive" if score > 0 else "negative" if score < 0 else "neutral"


def route(message: str) -> Agent:
    words = set(message.lower().replace("?", "").replace(".", "").split())
    scores = {name: len(words & keywords) for name, keywords in KEYWORDS.items()}
    selected = max(scores, key=scores.get)
    return AGENTS[selected] if scores[selected] else AGENTS["faq"]


def route_many(message: str, maximum: int = 3) -> list[Agent]:
    cleaned = message.lower()
    words = set(__import__("re").findall(r"[a-z0-9]+", cleaned))
    ranked = sorted(
        ((name, len(words & keywords)) for name, keywords in KEYWORDS.items()),
        key=lambda item: item[1],
        reverse=True,
    )
    selected = [AGENTS[name] for name, score in ranked if score > 0][:maximum]
    if detect_sentiment(message) == "negative" and AGENTS["complaint"] not in selected:
        selected = [AGENTS["complaint"], *selected][:maximum]
    return selected or [AGENTS["faq"]]
