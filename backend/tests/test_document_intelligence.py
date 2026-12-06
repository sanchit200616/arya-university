from app.services.document_intelligence import validate_document

def test_pdf_signature_accepted():
    assert validate_document("transcript.pdf", b"%PDF-1.7\\n") [0] is True

def test_mismatched_signature_rejected():
    ok, message = validate_document("transcript.pdf", b"not a pdf")
    assert not ok and "signature" in message.lower()

def test_unsupported_extension_rejected():
    assert validate_document("payload.exe", b"MZ")[0] is False
