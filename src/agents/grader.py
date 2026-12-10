from __future__ import annotations

from .base import BaseAgent


class GraderAgent(BaseAgent):
    name = "grader"

    def execute(self, state):
        if hasattr(state.llm, "chat_json"):
            schema = {"type": "object", "additionalProperties": False, "properties": {"sufficient": {"type": "boolean"}, "accepted_ids": {"type": "array", "items": {"type": "string"}}, "missing": {"type": "string"}}, "required": ["sufficient", "accepted_ids", "missing"]}
            evidence = "\n".join(f"{x.chunk_id}: {x.text}" for x in state.retrieved)
            result, _ = state.llm.chat_json([{"role": "system", "content": "Grade whether the evidence can answer the question. Accept only relevant chunk IDs."}, {"role": "user", "content": f"Question: {state.question}\nEvidence:\n{evidence}"}], schema)
        else:
            result = {"sufficient": bool(state.retrieved), "accepted_ids": [x.chunk_id for x in state.retrieved[:3]], "missing": "" if state.retrieved else "No evidence"}
        accepted_ids = set(result.get("accepted_ids", []))
        state.accepted = [item for item in state.retrieved if item.chunk_id in accepted_ids]
        return result
