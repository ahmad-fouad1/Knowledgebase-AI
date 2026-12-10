from __future__ import annotations

from .agents.supervisor import SupervisorAgent
from .models import ConversationState, QueryResult, RetrievalConfig, SharedState


def _resolve_follow_up(question: str, history: list[dict[str, str]]) -> str:
    if not history:
        return question
    normalized = question.strip().lower()
    follow_up = normalized.startswith(("and ", "also ", "what about", "how about", "why ", "does it", "can it", "what does it"))
    if not follow_up:
        return question
    previous_user = next((item["content"] for item in reversed(history) if item.get("role") == "user"), "")
    return f"Previous user question: {previous_user}\nFollow-up question: {question}" if previous_user else question


def run_agentic_query(question, index, llm, conversation_id, history=None, retrieval_config=None, event_callback=None) -> QueryResult:
    history = history or []
    state = SharedState(
        question=_resolve_follow_up(question, history),
        conversation_id=conversation_id,
        history=history,
        index=index,
        llm=llm,
        retrieval_config=retrieval_config or RetrievalConfig(),
        event_callback=event_callback,
    )
    SupervisorAgent().run(state)
    return QueryResult(state.answer, state.citations, state.events, state.route, state.verification_status, state.retrieval_rounds, state)
