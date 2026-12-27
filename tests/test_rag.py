from app.rag_pipeline import RagPipeline


class FakeStore:
    def search(self, embedding, top_k=4):
        return [{
            "text": "Throughput is transactions per unit time.",
            "metadata": {"source": "glossary.txt"},
            "distance": 0.1,
        }]


class FakeLLM:
    def generate(self, prompt, system=None):
        return "Throughput is transactions processed per unit time."


def test_rag_sources(monkeypatch):
    monkeypatch.setattr("app.rag_pipeline.embed_query", lambda question: [1.0])
    result = RagPipeline(vector_store=FakeStore(), llm_client=FakeLLM()).ask(
        "What is throughput?"
    )
    assert "glossary.txt" in result["sources"]
