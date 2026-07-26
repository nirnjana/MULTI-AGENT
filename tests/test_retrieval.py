from app.config import settings
from app.retrieval import KnowledgeBase


def test_refund_query_retrieves_refund_policy():
    knowledge = KnowledgeBase(settings.knowledge_path)
    results = knowledge.search("How many days does a refund take?")
    assert results
    assert results[0].chunk.file == "refund-policy.md"


def test_empty_query_has_no_results():
    knowledge = KnowledgeBase(settings.knowledge_path)
    assert knowledge.search("") == []

