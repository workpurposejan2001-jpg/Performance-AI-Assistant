from app.vector_store import VectorStore


def test_add_search_and_list(tmp_path):
    store = VectorStore(str(tmp_path))
    records = [{
        "text": "Throughput is transactions processed per unit time.",
        "metadata": {"source": "glossary.txt", "chunk": 0},
    }]
    assert store.add_documents(records, [[1.0, 0.0]]) == 1
    assert store.list_documents() == ["glossary.txt"]
    results = store.search([1.0, 0.0], top_k=1)
    assert results and results[0]["text"].startswith("Throughput")
