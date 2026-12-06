"""Regression tests for semantic retrieval provider and query boundaries."""
import pytest
from app.services import semantic_retrieval as sr


def test_embedding_rejects_empty_and_oversized_batches():
    with pytest.raises(ValueError):
        sr._embed([])
    with pytest.raises(ValueError):
        sr._embed(["x"] * (sr.BATCH_SIZE + 1))


def test_embedding_rejects_incomplete_provider_response(monkeypatch):
    class Response:
        def raise_for_status(self): pass
        def json(self): return {"data": [{"index": 0, "embedding": [0.1, 0.2]}]}
    monkeypatch.setattr(sr.settings, "openai_api_key", "test-key")
    monkeypatch.setattr(sr.httpx, "post", lambda *a, **k: Response())
    with pytest.raises(RuntimeError, match="incomplete batch"):
        sr._embed(["first", "second"])


def test_embedding_rejects_non_finite_vector(monkeypatch):
    class Response:
        def raise_for_status(self): pass
        def json(self): return {"data": [{"index": 0, "embedding": [float("nan")]}]}
    monkeypatch.setattr(sr.settings, "openai_api_key", "test-key")
    monkeypatch.setattr(sr.httpx, "post", lambda *a, **k: Response())
    with pytest.raises(RuntimeError, match="invalid vector"):
        sr._embed(["query"])


def test_embedding_rejects_mixed_dimensions(monkeypatch):
    class Response:
        def raise_for_status(self): pass
        def json(self): return {"data": [
            {"index": 0, "embedding": [0.1, 0.2]},
            {"index": 1, "embedding": [0.1]},
        ]}
    monkeypatch.setattr(sr.settings, "openai_api_key", "test-key")
    monkeypatch.setattr(sr.httpx, "post", lambda *a, **k: Response())
    with pytest.raises(RuntimeError, match="dimensions"):
        sr._embed(["one", "two"])


def test_chunker_normalizes_whitespace_and_empty_input():
    assert sr.split_chunks("  alpha\n beta  ") == ["alpha beta"]
    assert sr.split_chunks("  ") == []
