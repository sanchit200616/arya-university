"""Focused regression tests for document intake trust boundaries."""
from app.services.document_intelligence import validate_document, scan_with_clamav


def test_document_extension_is_case_insensitive():
    assert validate_document("transcript.PDF", b"%PDF-1.7\n")[0] is True


def test_document_rejects_extension_signature_mismatch():
    ok, reason = validate_document("identity.pdf", b"MZ executable bytes")
    assert ok is False
    assert "signature" in reason.lower()


def test_document_rejects_unsupported_and_empty_files():
    assert validate_document("payload.exe", b"MZ")[0] is False
    assert validate_document("empty.pdf", b"")[0] is False


def test_document_validation_does_not_claim_authenticity():
    ok, message = validate_document("proof.pdf", b"%PDF-1.4\n")
    assert ok is True
    assert "authenticity is not verified" in message


def test_missing_clamav_is_explicitly_not_scanned(monkeypatch):
    monkeypatch.setattr("app.services.document_intelligence.shutil.which", lambda _: None)
    result = scan_with_clamav("/tmp/not-a-real-file")
    assert result["available"] is False
    assert result["status"] == "NOT_SCANNED"
