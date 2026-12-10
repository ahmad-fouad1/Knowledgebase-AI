from src.agents import BaseAgent, GraderAgent, GeneratorAgent, PlannerAgent, RerankerAgent, RetrieverAgent, RouterAgent, VerifierAgent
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
