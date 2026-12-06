import pytest
from app.core import config
from app.services.semantic_retrieval import cosine, split_chunks
import secrets

def test_production_configuration_rejects_missing_shared_rate_limiter(monkeypatch):
    monkeypatch.setattr(config.settings, "environment", "production")
    monkeypatch.setattr(config.settings, "jwt_secret", secrets.token_hex(32))
    monkeypatch.setattr(config.settings, "auto_create_schema", False)
    monkeypatch.setattr(config.settings, "demo_payment_mode", True)
    monkeypatch.setattr(config.settings, "database_url", "postgresql+psycopg://arya_university_demo:SyntheticDbPass2027@db/arya_university_demo?sslmode=require")
    monkeypatch.setattr(config.settings, "cors_origins", "https://example.com")
    monkeypatch.setattr(config.settings, "trusted_hosts", "example.com")
    monkeypatch.setattr(config.settings, "jwt_algorithm", "HS256")
    monkeypatch.setattr(config.settings, "bootstrap_admin_email", "admin@example.com")
    monkeypatch.setattr(config.settings, "bootstrap_admin_password", "a-unique-admin-password")
    monkeypatch.setattr(config.settings, "redis_url", None)
    with pytest.raises(RuntimeError, match="REDIS_URL"):
        config.validate_runtime_settings()


def test_production_configuration_rejects_plaintext_cors(monkeypatch):
    monkeypatch.setattr(config.settings, "environment", "production")
    monkeypatch.setattr(config.settings, "jwt_secret", secrets.token_hex(32))
    monkeypatch.setattr(config.settings, "auto_create_schema", False)
    monkeypatch.setattr(config.settings, "demo_payment_mode", True)
    monkeypatch.setattr(config.settings, "database_url", "postgresql+psycopg://arya_university_demo:SyntheticDbPass2027@db/arya_university_demo?sslmode=require")
    monkeypatch.setattr(config.settings, "redis_url", "rediss://:redis-secret@redis:6379/0")
    monkeypatch.setattr(config.settings, "trusted_hosts", "example.com")
    monkeypatch.setattr(config.settings, "cors_origins", "http://example.com")
    monkeypatch.setattr(config.settings, "jwt_algorithm", "HS256")
    monkeypatch.setattr(config.settings, "bootstrap_admin_email", "admin@example.com")
    monkeypatch.setattr(config.settings, "bootstrap_admin_password", "a-unique-admin-password")
    with pytest.raises(RuntimeError, match="HTTPS origins"):
        config.validate_runtime_settings()


def test_chunking_preserves_text_and_has_overlap():
    source = "alpha " * 500
    chunks = split_chunks(source, size=200, overlap=30)
    assert len(chunks) > 1
    assert all(chunks)
    assert chunks[0][-20:] in chunks[1]


def test_cosine_similarity_handles_mismatched_dimensions():
    assert cosine([1.0, 0.0], [1.0]) == 0.0
    assert cosine([1.0, 0.0], [1.0, 0.0]) == pytest.approx(1.0)
