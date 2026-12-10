import re

from src.agents import BaseAgent, GraderAgent, GeneratorAgent, PlannerAgent, RerankerAgent, RetrieverAgent, RouterAgent, SupervisorAgent, VerifierAgent
from src.indexer import HashingEmbedder, IndexStore
from src.models import SharedState


class FakeLLM:
    def chat_json(self, messages, schema):
        text = messages[-1]["content"]
        if "Classify" in messages[0]["content"]:
            return {"route": "knowledge", "summary": "documentation request", "clarification": ""}, {}
        if "subquestions" in messages[0]["content"]:
            return {"complex": False, "subquestions": [text]}, {}
        if "Rewrite" in messages[0]["content"]:
            return {"query": "python functions", "summary": "rewritten"}, {}
        if "Grade" in messages[0]["content"]:
            ids = text.split("\n")[1].split(":")[0] if "\n" in text else ""
            return {"sufficient": True, "accepted_ids": [ids], "missing": ""}, {}
        return {"status": "pass", "reason": "supported"}, {}

    def chat_text(self, messages):
        return "The evidence says functions return values [one.txt | abc-c1 | page n/a].", {}


class CitationLLM:
    def chat_json(self, messages, schema):
        system = messages[0]["content"]
        if "Classify" in system:
            return {"route": "knowledge", "summary": "documentation request", "clarification": ""}, {}
        if "subquestions" in system:
            return {"complex": False, "subquestions": ["Python functions"]}, {}
        if "Grade" in system:
            ids = re.findall(r"([a-f0-9]+-c\d+):", messages[-1]["content"])
            return {"sufficient": True, "accepted_ids": ids[:1], "missing": ""}, {}
        if "Verify" in system:
            return {"status": "pass", "reason": "The citation is supported."}, {}
        return {"query": "Python functions", "summary": "rewritten"}, {}

    def chat_text(self, messages):
        context = messages[-1]["content"]
        match = re.search(r"\[([^|]+) \| ([^|]+) \| page ([^\]]+)\]", context)
        assert match, "Generator did not receive citation-ready evidence"
        return f"Functions return values [{match.group(1)} | {match.group(2)} | page {match.group(3)}].", {}


def make_state(tmp_path):
    source = tmp_path / "one.txt"
    source.write_text("Python functions return values and can use annotations.", encoding="utf-8")
    index = IndexStore(tmp_path / "index", embedder=HashingEmbedder())
    index.build([source], chunk_size=200, overlap=20)
    return SharedState("What do Python functions return?", "test", [], index, FakeLLM())


def test_agents_have_independent_run_interfaces(tmp_path):
    state = make_state(tmp_path)
    agents = [RouterAgent(), PlannerAgent(), RetrieverAgent(), RerankerAgent(), GraderAgent(), GeneratorAgent(), VerifierAgent()]
    for agent in agents:
        result = agent.run(state)
        assert isinstance(result.success, bool)
    assert state.events
    assert all(event.agent for event in state.events)


def test_sources_payload_contains_citation_fields(tmp_path):
    state = make_state(tmp_path)
    state.llm = CitationLLM()
    SupervisorAgent().run(state)
    assert state.citations
    citation = state.citations[0]
    assert citation["document"] == "one.txt"
    assert citation["chunk_id"]
    assert "page" in citation
    assert citation["excerpt"]
    assert citation["cited_in_answer"] is True
