from __future__ import annotations

from .base import BaseAgent


class PlannerAgent(BaseAgent):
    name = "planner"

    def execute(self, state):
        if hasattr(state.llm, "chat_json"):
            schema = {"type": "object", "additionalProperties": False, "properties": {"complex": {"type": "boolean"}, "subquestions": {"type": "array", "items": {"type": "string"}}}, "required": ["complex", "subquestions"]}
            result, _ = state.llm.chat_json([{"role": "system", "content": "Decide whether the question needs multiple retrieval subquestions. Return concise subquestions only when useful."}, {"role": "user", "content": state.question}], schema)
        else:
            complex_request = " and " in state.question.lower() or len(state.question.split()) > 18
            result = {"complex": complex_request, "subquestions": [part.strip() for part in state.question.split(" and ")] if complex_request else [state.question]}
        state.subquestions = result.get("subquestions") or [state.question]
        return result
