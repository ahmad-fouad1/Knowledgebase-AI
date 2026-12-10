from __future__ import annotations

import time

from ..models import AgentEvent, AgentResult, SharedState


class BaseAgent:
    name = "agent"

    def run(self, state: SharedState) -> AgentResult:
        started = time.perf_counter()
        state.active_agent = self.name
        self._notify(state)
        try:
            output = self.execute(state)
            result = AgentResult(True, output or {})
            event = AgentEvent(self.name, "success", self.summary(output or {}), (time.perf_counter() - started) * 1000, retrieval_count=len(state.retrieved))
        except Exception as exc:
            result = AgentResult(False, {}, str(exc))
            event = AgentEvent(self.name, "error", "Agent execution failed", (time.perf_counter() - started) * 1000, error=str(exc), retrieval_count=len(state.retrieved))
        state.events.append(event)
        state.active_agent = ""
        self._notify(state)
        return result

    @staticmethod
    def _notify(state: SharedState) -> None:
        if state.event_callback:
            try:
                state.event_callback(state)
            except Exception:
                # UI progress must never break the actual agent workflow.
                pass

    def execute(self, state: SharedState) -> dict:
        raise NotImplementedError

    def summary(self, output: dict) -> str:
        return str(output.get("summary", "completed"))[:240]
