from __future__ import annotations

from .base import BaseAgent
from ..indexer import tokenize


class RerankerAgent(BaseAgent):
    name = "reranker"

    def execute(self, state):
        terms = set(tokenize(state.question))
        for item in state.retrieved:
            overlap = len(terms.intersection(tokenize(item.text)))
            item.score = 0.8 * item.score + 0.2 * min(overlap / max(len(terms), 1), 1.0)
        state.retrieved.sort(key=lambda item: item.score, reverse=True)
        return {"count": len(state.retrieved), "summary": "Reranked candidates by retrieval score and question overlap"}
