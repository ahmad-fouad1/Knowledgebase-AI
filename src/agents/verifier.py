from __future__ import annotations

import re

from .base import BaseAgent


class VerifierAgent(BaseAgent):
    name = "verifier"

    def execute(self, state):
        valid_ids = {item.chunk_id for item in state.accepted}
        cited_ids = set(re.findall(r"\|\s*([^|\]]+)\s*\|", state.answer))
        invalid = [item for item in cited_ids if item.strip() not in valid_ids]
        if state.route == "knowledge" and not state.accepted:
            status, reason = "fail", "The answer has no accepted evidence."
        elif state.route == "knowledge" and not cited_ids:
            status, reason = "fail", "The answer did not include a source citation."
        elif invalid:
            status, reason = "fail", "The answer contains a citation that is not in the accepted evidence."
        elif hasattr(state.llm, "chat_json"):
            schema = {"type": "object", "additionalProperties": False, "properties": {"status": {"type": "string", "enum": ["pass", "revise", "retrieve"]}, "reason": {"type": "string"}}, "required": ["status", "reason"]}
            evidence = "\n".join(f"{x.chunk_id}: {x.text}" for x in state.accepted)
            result, _ = state.llm.chat_json([{"role": "system", "content": "Verify whether the answer is supported by the supplied evidence and citations. Do not reveal hidden reasoning."}, {"role": "user", "content": f"Answer: {state.answer}\nEvidence:\n{evidence}"}], schema)
            status, reason = result["status"], result["reason"]
        else:
            status, reason = "pass", "Citations are structurally valid."
        state.verification_status, state.verification_reason = status, reason
        return {"status": status, "reason": reason, "summary": reason}
