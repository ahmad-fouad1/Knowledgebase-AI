from __future__ import annotations

import json
import re
import time
from pathlib import Path

from .models import RetrievalConfig
from .orchestrator import run_agentic_query


def load_cases(path: str | Path) -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _correctness(answer: str, case: dict) -> float:
    expected = [term.lower() for term in case.get("expected_terms", [])]
    if not expected:
        return 1.0 if answer.strip() else 0.0
    found = sum(term in answer.lower() for term in expected)
    return found / len(expected)


def _citation_validity(answer: str, result) -> float:
    if result.route != "knowledge":
        return 1.0
    if not result.citations:
        return 0.0
    accepted = {item.chunk_id for item in result.state.accepted}
    cited = [item for item in result.citations if item.get("cited_in_answer", False)]
    return 1.0 if cited and all(item["chunk_id"] in accepted for item in cited) else 0.0


def _traditional_citation_validity(answer: str, retrieved) -> float:
    if not retrieved:
        return 0.0
    valid_ids = {item.chunk_id for item in retrieved}
    cited_ids = {item.strip() for item in re.findall(r"\|\s*([^|\]]+)\s*\|", answer)}
    return 1.0 if cited_ids and cited_ids.issubset(valid_ids) else 0.0


def compare_question(index, llm, question: str, retrieval_config: RetrievalConfig | None = None) -> dict:
    """Compare the three answer modes for one user-provided question."""
    config = retrieval_config or RetrievalConfig()
    started = time.perf_counter()
    direct, direct_usage = llm.chat_text([
        {"role": "system", "content": "Answer the question directly and briefly."},
        {"role": "user", "content": question},
    ])
    direct_latency = (time.perf_counter() - started) * 1000

    started = time.perf_counter()
    retrieved = index.search(question, config.top_k, config.mode, config.alpha)
    context = "\n".join(f"[{item.document} | {item.chunk_id} | page {item.page or 'n/a'}] {item.text}" for item in retrieved)
    traditional, traditional_usage = llm.chat_text([
        {"role": "system", "content": "Answer only from the supplied context and cite chunks exactly as [document | chunk_id | page N]."},
        {"role": "user", "content": f"Question: {question}\nContext:\n{context}"},
    ])
    traditional_latency = (time.perf_counter() - started) * 1000

    agentic = run_agentic_query(
        question, index, llm, "comparison-question", retrieval_config=config
    )

    rows = [
        {
            "mode": "direct_llm", "answer": direct, "citation_validity": 1.0,
            "latency_ms": round(direct_latency, 1), "agent_calls": 1,
            "retrieval_rounds": 0, "tokens": direct_usage.get("total_tokens", 0),
        },
        {
            "mode": "traditional_rag", "answer": traditional,
            "citation_validity": _traditional_citation_validity(traditional, retrieved),
            "latency_ms": round(traditional_latency, 1), "agent_calls": 1,
            "retrieval_rounds": 1, "tokens": traditional_usage.get("total_tokens", 0),
        },
        {
            "mode": "agentic_rag", "answer": agentic.answer,
            "citation_validity": _citation_validity(agentic.answer, agentic),
            "latency_ms": round(sum(event.duration_ms for event in agentic.events), 1),
            "agent_calls": len(agentic.events), "retrieval_rounds": agentic.retrieval_rounds,
            "tokens": 0,
        },
    ]
    summary = [{key: row[key] for key in ["mode", "citation_validity", "latency_ms", "agent_calls", "retrieval_rounds", "tokens"]} for row in rows]
    return {"question": question, "rows": rows, "summary": summary, "agentic_result": agentic}


def run_evaluation(index, llm, cases: list[dict]) -> dict:
    rows = []
    for case in cases:
        question = case["question"]
        started = time.perf_counter()
        direct, usage = llm.chat_text([{"role": "system", "content": "Answer the question directly and briefly."}, {"role": "user", "content": question}])
        direct_latency = (time.perf_counter() - started) * 1000
        traditional_started = time.perf_counter()
        retrieved = index.search(question, 5, "hybrid", 0.65)
        context = "\n".join(f"[{item.document} | {item.chunk_id} | page {item.page or 'n/a'}] {item.text}" for item in retrieved)
        traditional, traditional_usage = llm.chat_text([{"role": "system", "content": "Answer only from the supplied context and cite chunks in square brackets."}, {"role": "user", "content": f"Question: {question}\nContext:\n{context}"}])
        traditional_latency = (time.perf_counter() - traditional_started) * 1000
        agentic = run_agentic_query(question, index, llm, f"eval-{case['id']}")
        rows.extend([
            {"id": case["id"], "category": case["category"], "mode": "direct_llm", "answer": direct, "correctness": _correctness(direct, case), "citation_validity": 1.0, "latency_ms": round(direct_latency, 1), "agent_calls": 1, "retrieval_rounds": 0, "tokens": usage.get("total_tokens", 0)},
            {"id": case["id"], "category": case["category"], "mode": "traditional_rag", "answer": traditional, "correctness": _correctness(traditional, case), "citation_validity": 1.0 if retrieved else 0.0, "latency_ms": round(traditional_latency, 1), "agent_calls": 1, "retrieval_rounds": 1, "tokens": traditional_usage.get("total_tokens", 0)},
            {"id": case["id"], "category": case["category"], "mode": "agentic_rag", "answer": agentic.answer, "correctness": _correctness(agentic.answer, case), "citation_validity": _citation_validity(agentic.answer, agentic), "latency_ms": round(sum(e.duration_ms for e in agentic.events), 1), "agent_calls": len(agentic.events), "retrieval_rounds": agentic.retrieval_rounds, "tokens": 0},
        ])
    summary = []
    for mode in ["direct_llm", "traditional_rag", "agentic_rag"]:
        subset = [row for row in rows if row["mode"] == mode]
        summary.append({"mode": mode, "questions": len(subset), "avg_correctness": round(sum(r["correctness"] for r in subset) / max(len(subset), 1), 3), "avg_citation_validity": round(sum(r["citation_validity"] for r in subset) / max(len(subset), 1), 3), "avg_latency_ms": round(sum(r["latency_ms"] for r in subset) / max(len(subset), 1), 1), "avg_agent_calls": round(sum(r["agent_calls"] for r in subset) / max(len(subset), 1), 1), "avg_retrieval_rounds": round(sum(r["retrieval_rounds"] for r in subset) / max(len(subset), 1), 1)})
    return {"rows": rows, "summary": summary}
