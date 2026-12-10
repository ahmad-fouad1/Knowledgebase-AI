from __future__ import annotations

from .base import BaseAgent


class GeneratorAgent(BaseAgent):
    name = "generator"

    def execute(self, state):
        if state.route == "general":
            context = "No document context is available. Do not invent citations."
        else:
            context = "\n".join(f"[{x.document} | {x.chunk_id} | page {x.page or 'n/a'}]\n{x.text}" for x in state.accepted)
            if not context:
                context = "No sufficient evidence was retrieved. State that clearly."
        if hasattr(state.llm, "chat_text"):
            answer, _ = state.llm.chat_text([{"role": "system", "content": "Answer concisely. For document-grounded answers, cite sources exactly as [document | chunk_id | page N]. Never create citations that are not in the evidence."}, {"role": "user", "content": f"Question: {state.question}\nContext:\n{context}"}])
        else:
            answer = "I could not generate an answer because no language model is configured." if not state.accepted else state.accepted[0].text
        state.answer = answer.strip()
        state.citations = [
            {
                "document": x.document,
                "chunk_id": x.chunk_id,
                "page": x.page,
                "excerpt": x.text,
                "cited_in_answer": x.chunk_id in state.answer,
            }
            for x in state.accepted
        ]
        return {"answer": state.answer, "citation_count": len(state.citations), "summary": "Generated answer with grounded citation instructions"}
