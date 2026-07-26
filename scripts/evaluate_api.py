import argparse
import json
from pathlib import Path
import statistics
import sys
import time

import httpx


ROOT = Path(__file__).resolve().parent.parent


def percentile(values, fraction):
    ordered = sorted(values)
    index = min(len(ordered) - 1, round((len(ordered) - 1) * fraction))
    return ordered[index]


parser = argparse.ArgumentParser()
parser.add_argument("--base-url", default="http://127.0.0.1:8000")
parser.add_argument("--output", default=str(ROOT / "docs" / "EVALUATION_RESULTS.md"))
args = parser.parse_args()

cases = json.loads((ROOT / "datasets" / "evaluation.json").read_text(encoding="utf-8"))
route_hits = retrieval_hits = retrieval_cases = 0
latencies = []
rows = []

with httpx.Client(base_url=args.base_url, timeout=30) as client:
    health = client.get("/api/health")
    health.raise_for_status()
    for case in cases:
        started = time.perf_counter()
        response = client.post("/api/chat", json={"message": case["query"]})
        latency_ms = (time.perf_counter() - started) * 1000
        response.raise_for_status()
        result = response.json()
        agent_hit = case["agent"] in result["agents"]
        sources = [source["file"] for source in result["sources"]]
        source_hit = case["source"] in sources if case["source"] else None
        route_hits += agent_hit
        if case["source"]:
            retrieval_cases += 1
            retrieval_hits += source_hit
        latencies.append(latency_ms)
        rows.append((case["query"], ", ".join(result["agents"]), "yes" if agent_hit else "no",
                     ", ".join(sources), "n/a" if source_hit is None else "yes" if source_hit else "no",
                     f"{latency_ms:.1f}"))

route_accuracy = route_hits / len(cases)
retrieval_recall = retrieval_hits / retrieval_cases
content = f"""# Evaluation Results

Generated against `{args.base_url}` using `{health.json()['retrieval_backend']}` retrieval.

| Metric | Result |
|---|---:|
| Routing accuracy | {route_accuracy:.1%} ({route_hits}/{len(cases)}) |
| Retrieval recall@3 | {retrieval_recall:.1%} ({retrieval_hits}/{retrieval_cases}) |
| Mean response time | {statistics.mean(latencies):.1f} ms |
| Median response time | {statistics.median(latencies):.1f} ms |
| P95 response time | {percentile(latencies, .95):.1f} ms |

| Query | Selected agents | Route correct | Retrieved sources | Source found | Latency (ms) |
|---|---|---:|---|---:|---:|
"""
for row in rows:
    content += "| " + " | ".join(value.replace("|", "\\|") for value in row) + " |\n"

Path(args.output).write_text(content, encoding="utf-8")
print(content)
sys.exit(0 if route_accuracy >= 0.8 and retrieval_recall >= 0.8 else 1)

