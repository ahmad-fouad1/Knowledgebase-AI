from __future__ import annotations

from .base import BaseAgent


class RouterAgent(BaseAgent):
    name = "router"

    def execute(self, state):
        if hasattr(state.llm, "chat_json"):
            schema = {"type": "object", "additionalProperties": False, "properties": {"route": {"type": "string", "enum": ["general", "knowledge", "clarification"]}, "summary": {"type": "string"}, "clarification": {"type": "string"}}, "required": ["route", "summary", "clarification"]}
            result, _ = state.llm.chat_json([{"role": "system", "content": "Classify the user request. knowledge means the indexed documentation is needed. general means answer without documents. clarification means the request is too ambiguous."}, {"role": "user", "content": state.question}], schema)
        else:
            words = state.question.lower().split()
            route = "clarification" if len(words) < 2 else ("knowledge" if any(x in state.question.lower() for x in ["documentation", "python", "code", "api", "how", "what", "why"]) else "general")
            result = {"route": route, "summary": "Heuristic route", "clarification": "Please provide a more specific question." if route == "clarification" else ""}
        state.route = result["route"]
        state.decision_summary = result["summary"]
        state.needs_clarification = state.route == "clarification"
        state.clarification = result.get("clarification", "")
        return result
