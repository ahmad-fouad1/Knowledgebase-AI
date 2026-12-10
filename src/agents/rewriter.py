from __future__ import annotations

from .base import BaseAgent


class QueryRewriterAgent(BaseAgent):
    name = "query_rewriter"

    def execute(self, state):
        previous = state.queries[-1] if state.queries else ""
        if hasattr(state.llm, "chat_json"):
            schema = {"type": "object", "additionalProperties": False, "properties": {"query": {"type": "string"}, "summary": {"type": "string"}}, "required": ["query", "summary"]}
            result, _ = state.llm.chat_json([{"role": "system", "content": "Rewrite a search query for programming documentation. Do not repeat the previous query."}, {"role": "user", "content": f"Question: {state.question}\nPrevious query: {previous}"}], schema)
        else:
            result = {"query": f"{state.question} implementation reference details", "summary": "Expanded documentation terms"}
        query = result["query"].strip()
        if query and query not in state.queries:
            state.queries.append(query)
        return result
