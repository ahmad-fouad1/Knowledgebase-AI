from __future__ import annotations

from .base import BaseAgent


class RetrieverAgent(BaseAgent):
    name = "retriever"

    def execute(self, state):
        queries = list(dict.fromkeys(state.queries or [state.question]))
        merged = {}
        for query in queries:
            for item in state.index.search(query, state.retrieval_config.top_k, state.retrieval_config.mode, state.retrieval_config.alpha):
                existing = merged.get(item.chunk_id)
                if existing is None or item.score > existing.score:
                    merged[item.chunk_id] = item
        state.retrieved = sorted(merged.values(), key=lambda item: item.score, reverse=True)[: state.retrieval_config.top_k]
        state.retrieval_rounds += 1
        return {"query_count": len(queries), "count": len(state.retrieved), "summary": f"Retrieved {len(state.retrieved)} candidate chunks from {len(queries)} query variant(s)"}
