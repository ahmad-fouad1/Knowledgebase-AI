from __future__ import annotations

from .base import BaseAgent
from .grader import GraderAgent
from .generator import GeneratorAgent
from .planner import PlannerAgent
from .reranker import RerankerAgent
from .retriever import RetrieverAgent
from .rewriter import QueryRewriterAgent
from .router import RouterAgent
from .verifier import VerifierAgent


class SupervisorAgent(BaseAgent):
    name = "supervisor"

    def execute(self, state):
        RouterAgent().run(state)
        if state.needs_clarification:
            state.answer = state.clarification or "Please clarify your question."
            return {"route": "clarification", "summary": "Asked user for clarification"}
        if state.route == "general":
            GeneratorAgent().run(state)
            VerifierAgent().run(state)
            return {"route": "general", "summary": "Completed general-answer path"}

        PlannerAgent().run(state)
        state.queries = list(dict.fromkeys(state.subquestions or [state.question]))
        for round_number in range(state.max_retrieval_rounds):
            RetrieverAgent().run(state)
            RerankerAgent().run(state)
            GraderAgent().run(state)
            if state.accepted:
                break
            if round_number < state.max_retrieval_rounds - 1:
                QueryRewriterAgent().run(state)
        if not state.accepted:
            state.answer = "I could not find sufficient evidence in the knowledge base to answer this question."
            state.verification_status = "insufficient"
            return {"route": "knowledge", "summary": "Returned an insufficient-evidence response"}
        GeneratorAgent().run(state)
        VerifierAgent().run(state)
        if state.verification_status in {"revise", "fail"} and state.retries < 1:
            state.retries += 1
            GeneratorAgent().run(state)
            VerifierAgent().run(state)
        return {"route": "knowledge", "summary": "Completed bounded knowledge path"}
