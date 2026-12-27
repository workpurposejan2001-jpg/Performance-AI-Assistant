import requests

import pytest

from app.llm import (
    OllamaClient,
    OllamaConnectionError,
    OllamaModelError,
)


class FakeResponse:
    def __init__(self, status_code=200, payload=None):
        self.status_code = status_code
        self._payload = payload or {}
        self.ok = 200 <= status_code < 400

    def json(self):
        return self._payload


def test_generate(monkeypatch):
    def fake_post(*args, **kwargs):
        return FakeResponse(payload={"response": " A performance test."})

    monkeypatch.setattr(requests, "post", fake_post)
    assert OllamaClient(model="tinyllama").generate("What is performance testing?") == (
        "A performance test."
    )


def test_empty_prompt():
    with pytest.raises(ValueError):
        OllamaClient().generate(" ")


def test_connection_error(monkeypatch):
    def fake_post(*args, **kwargs):
        raise requests.ConnectionError("offline")

    monkeypatch.setattr(requests, "post", fake_post)
    with pytest.raises(OllamaConnectionError):
        OllamaClient().generate("Hello")


def test_missing_model(monkeypatch):
    monkeypatch.setattr(
        requests, "post", lambda *args, **kwargs: FakeResponse(status_code=404)
    )
    with pytest.raises(OllamaModelError):
        OllamaClient(model="missing").generate("Hello")


def test_curated_performance_answers():
    from app.performance_knowledge import curated_answer

    answer = curated_answer("Explain Little's Law")
    assert "L = lambda x W" in answer

    assert curated_answer("What is TPS?") is not None
