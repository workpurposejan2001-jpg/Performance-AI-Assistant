import app.embeddings as embeddings


class FakeModel:
    def encode(self, values, convert_to_numpy=True):
        import numpy as np

        return np.array([[float(len(value)), 1.0] for value in values])


def test_embed_texts(monkeypatch):
    monkeypatch.setattr(embeddings, "_MODEL", FakeModel())
    vectors = embeddings.embed_texts(["abc", "performance"])
    assert vectors[0][0] == 3.0
    assert len(vectors) == 2
