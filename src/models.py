from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class RetrievalConfig:
    top_k: int = 5
    mode: str = "hybrid"
    alpha: float = 0.65
    chunk_size: int = 800
    overlap: int = 120


@dataclass
class RetrievalResult:
    document_id: str
    document: str
    chunk_id: str
    text: str
    page: Optional[int]
    semantic_score: float = 0.0
    keyword_score: float = 0.0
    score: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return self.__dict__.copy()


@dataclass
class AgentEvent:
    agent: str
    status: str
    summary: str
    duration_ms: float = 0.0
    route: str = ""
    error: str = ""
    retrieval_count: int = 0
    verification: str = ""

    def to_dict(self) -> dict[str, Any]:
        return self.__dict__.copy()


@dataclass
class AgentResult:
    success: bool
    output: dict[str, Any] = field(default_factory=dict)
    error: str = ""


@dataclass
class ConversationState:
    conversation_id: str
    history: list[dict[str, str]] = field(default_factory=list)


@dataclass
class SharedState:
    question: str
    conversation_id: str
    history: list[dict[str, str]]
    index: Any
    llm: Any
    retrieval_config: RetrievalConfig = field(default_factory=RetrievalConfig)
    route: str = ""
    decision_summary: str = ""
    subquestions: list[str] = field(default_factory=list)
    queries: list[str] = field(default_factory=list)
    retrieved: list[RetrievalResult] = field(default_factory=list)
    accepted: list[RetrievalResult] = field(default_factory=list)
    answer: str = ""
    citations: list[dict[str, Any]] = field(default_factory=list)
    events: list[AgentEvent] = field(default_factory=list)
    verification_status: str = ""
    verification_reason: str = ""
    needs_clarification: bool = False
    clarification: str = ""
    retrieval_rounds: int = 0
    retries: int = 0
    max_retrieval_rounds: int = 3
    active_agent: str = ""
    event_callback: Any = None


@dataclass
class QueryResult:
    answer: str
    citations: list[dict[str, Any]]
    events: list[AgentEvent]
    route: str
    verification_status: str
    retrieval_rounds: int
    state: SharedState
