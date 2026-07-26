import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.agents import route_many
from app.config import settings
from app.retrieval import KnowledgeBase


cases = json.loads((ROOT / "datasets" / "evaluation.json").read_text(encoding="utf-8"))
knowledge = KnowledgeBase(settings.knowledge_path)
route_hits = 0
retrieval_hits = 0
retrieval_cases = 0

for case in cases:
    predicted = [agent.name for agent in route_many(case["query"])]
    route_hits += case["agent"] in predicted
    retrieved = [result.chunk.file for result in knowledge.search(case["query"], limit=3)]
    if case["source"]:
        retrieval_cases += 1
        retrieval_hits += case["source"] in retrieved
    print(f"{case['query']}\n  agents={predicted} sources={retrieved}")

print(f"\nRouting accuracy: {route_hits / len(cases):.1%} ({route_hits}/{len(cases)})")
print(f"Retrieval recall@3: {retrieval_hits / retrieval_cases:.1%} ({retrieval_hits}/{retrieval_cases})")
