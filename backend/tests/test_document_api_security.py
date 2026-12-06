"""Document endpoint regression tests using synthetic data and mocked scans."""
import re
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.api import routes
from app.db.database import SessionLocal


@pytest.fixture
def client():
    return TestClient(app)


def account(client, role=None):
    email = f'doc-{uuid4().hex}@example.com'
    response = client.post('/api/v1/auth/register', json={
        'email': email, 'password': 'SyntheticPass123!', 'full_name': 'Synthetic User'})
    assert response.status_code == 200, response.text
    token = response.json()['access_token']
    if role:
        with SessionLocal() as db:
            user = db.query(routes.User).filter_by(email=email).one()
            user.role = role
            db.commit()
            token = routes.create_token(user)
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def owner(client):
    headers = account(client)
    response = client.post('/api/v1/applications', headers=headers, json={
        'programme_id': 1, 'academic_percentage': 92, 'subjects': ['Physics', 'Mathematics']})
    assert response.status_code == 200, response.text
    return headers, response.json()['id']


@pytest.fixture
def storage(monkeypatch, tmp_path):
    folder = tmp_path / 'uploads'
    folder.mkdir()
    monkeypatch.setattr(routes.settings, 'upload_dir', str(folder))
    return folder


def mock_scan(monkeypatch, status):
    monkeypatch.setattr(routes, 'scan_with_clamav', lambda path: {'status': status, 'detail': 'Synthetic scan'})
    calls = []
    def extract(path, suffix):
        calls.append(path)
        return {'available': True, 'text': 'Synthetic extracted text', 'method': 'test'}
    monkeypatch.setattr(routes, 'extract_text', extract)
    return calls


def upload(client, owner, name='demo.txt', content=b'Synthetic document'):
    headers, aid = owner
    return client.post(f'/api/v1/applications/{aid}/documents', headers=headers,
                       files={'file': (name, content, 'application/octet-stream')})


def count(aid):
    with SessionLocal() as db:
        return db.query(routes.Document).filter_by(application_id=aid).count()


def test_unauthenticated_upload(client, owner, storage):
    response = upload(client, ({}, owner[1]))
    assert response.status_code == 401
    assert not list(storage.iterdir())


def test_other_owner_upload(client, owner, storage):
    assert upload(client, (account(client), owner[1])).status_code == 404
    assert not list(storage.iterdir())


@pytest.mark.parametrize('name,content,expected', [
    ('empty.txt', b'', 400), ('demo.exe', b'demo', 415),
    ('fake.pdf', b'not a pdf', 415),
])
def test_invalid_upload(client, owner, storage, monkeypatch, name, content, expected):
    calls = mock_scan(monkeypatch, 'CLEAN')
    assert upload(client, owner, name, content).status_code == expected
    assert not calls and not list(storage.iterdir()) and count(owner[1]) == 0


def test_oversize(client, owner, storage, monkeypatch):
    monkeypatch.setattr(routes.settings, 'max_upload_bytes', 1024)
    assert upload(client, owner, content=b'x'*1025).status_code == 413
    assert not list(storage.iterdir()) and count(owner[1]) == 0


def test_infected_deleted(client, owner, storage, monkeypatch):
    calls = mock_scan(monkeypatch, 'INFECTED')
    assert upload(client, owner).status_code == 422
    assert not calls and not list(storage.iterdir()) and count(owner[1]) == 0


@pytest.mark.parametrize('status', ['NOT_SCANNED', 'ERROR'])
def test_unscanned_restricted(client, owner, storage, monkeypatch, status):
    calls = mock_scan(monkeypatch, status)
    response = upload(client, owner)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data['malware_scan']['status'] == status
    assert data['text_extraction']['method'] == 'deferred'
    assert not calls
    officer = account(client, 'officer')
    url = f"/api/v1/officer/documents/{data['id']}"
    assert client.get(url+'/download', headers=officer).status_code == 409
    assert client.patch(url+'/review', headers=officer, params={'status':'VERIFIED'}).status_code == 409
    with SessionLocal() as db:
        doc = db.get(routes.Document, data['id'])
        assert doc.extracted_text == '' and doc.verification_status == 'PENDING'


def test_clean_upload_privacy(client, owner, storage, monkeypatch):
    calls = mock_scan(monkeypatch, 'CLEAN')
    response = upload(client, owner, '../private-name.txt')
    assert response.status_code == 200, response.text
    data = response.json()
    assert len(calls) == 1
    assert re.fullmatch(rf'{owner[1]}_[0-9a-f]{{32}}\.txt', data['filename'])
    assert (storage / data['filename']).is_file()
    assert 'text' not in data['text_extraction']
    assert 'private-name' not in response.text
    assert count(owner[1]) == 1


def test_other_owner_analysis_and_list(client, owner, storage, monkeypatch):
    mock_scan(monkeypatch, 'CLEAN')
    response = upload(client, owner)
    assert response.status_code == 200, response.text
    other = account(client)
    url = f'/api/v1/applications/{owner[1]}/documents'
    assert client.get(url, headers=other).status_code == 404
    assert client.get(f"{url}/{response.json()['id']}/analysis", headers=other).status_code == 404


def test_officer_download_and_review(client, owner, storage, monkeypatch):
    mock_scan(monkeypatch, 'CLEAN')
    response = upload(client, owner)
    assert response.status_code == 200, response.text
    url = f"/api/v1/officer/documents/{response.json()['id']}"
    assert client.get(url+'/download', headers=owner[0]).status_code == 403
    assert client.patch(url+'/review', headers=owner[0], params={'status':'VERIFIED'}).status_code == 403
    officer = account(client, 'officer')
    result = client.get(url+'/download', headers=officer)
    assert result.status_code == 200, result.text
    assert result.content == b'Synthetic document'
    assert result.headers['cache-control'] == 'no-store'
    assert result.headers['x-content-type-options'] == 'nosniff'
    result = client.patch(url+'/review', headers=officer, params={'status':'VERIFIED'})
    assert result.status_code == 200, result.text
    assert result.json()['verification_status'] == 'VERIFIED'


def test_download_path_escape(client, owner, storage, monkeypatch):
    mock_scan(monkeypatch, 'CLEAN')
    response = upload(client, owner)
    assert response.status_code == 200, response.text
    doc_id = response.json()['id']
    outside = storage.parent / 'outside.txt'
    outside.write_text('Synthetic outside file')
    with SessionLocal() as db:
        doc = db.get(routes.Document, doc_id)
        doc.filename = '../outside.txt'
        db.commit()
    officer = account(client, 'officer')
    result = client.get(f'/api/v1/officer/documents/{doc_id}/download', headers=officer)
    assert result.status_code == 404
    assert 'Synthetic outside file' not in result.text
# =========================================================
# OFFICER DOCUMENT QUEUE SECURITY
# AU-SEC-026 / AU-SEC-027
# =========================================================


@pytest.mark.parametrize(
    "scan_status,expected_status",
    [
        ("CLEAN", "CLEAN"),
        ("NOT_SCANNED", "NOT_SCANNED"),
        ("ERROR", "ERROR"),
        ("INFECTED", "INFECTED"),
        ("UNKNOWN", "UNKNOWN"),
    ],
)
def test_officer_queue_scan_status(
    client,
    owner,
    storage,
    monkeypatch,
    scan_status,
    expected_status,
):
    mock_scan(monkeypatch, "CLEAN")

    response = upload(client, owner)
    assert response.status_code == 200, response.text

    document_id = response.json()["id"]

    # Simulate persisted document states using synthetic data.
    with SessionLocal() as db:
        document = db.get(routes.Document, document_id)
        document.scan_status = scan_status
        db.commit()

    officer = account(client, "officer")

    result = client.get(
        "/api/v1/officer/documents",
        headers=officer,
    )

    assert result.status_code == 200, result.text

    item = next(
        d for d in result.json()
        if d["id"] == document_id
    )

    assert item["scan_status"] == expected_status
    assert item["verification_status"] == "PENDING"
    assert "extracted_text" not in item
    assert "password_hash" not in item


def test_officer_queue_requires_authentication(client):
    result = client.get("/api/v1/officer/documents")

    assert result.status_code == 401


def test_officer_queue_rejects_applicant(client, owner):
    result = client.get(
        "/api/v1/officer/documents",
        headers=owner[0],
    )

    assert result.status_code == 403


def test_admin_can_access_document_queue(
    client,
    owner,
    storage,
    monkeypatch,
):
    mock_scan(monkeypatch, "CLEAN")

    response = upload(client, owner)
    assert response.status_code == 200, response.text

    document_id = response.json()["id"]
    admin = account(client, "admin")

    result = client.get(
        "/api/v1/officer/documents",
        headers=admin,
    )

    assert result.status_code == 200, result.text

    item = next(
        d for d in result.json()
        if d["id"] == document_id
    )

    assert item["scan_status"] == "CLEAN"


def test_unknown_scan_status_blocks_verification(
    client,
    owner,
    storage,
    monkeypatch,
):
    mock_scan(monkeypatch, "CLEAN")

    response = upload(client, owner)
    assert response.status_code == 200, response.text

    document_id = response.json()["id"]

    with SessionLocal() as db:
        document = db.get(routes.Document, document_id)
        document.scan_status = "UNKNOWN"
        db.commit()

    officer = account(client, "officer")

    result = client.patch(
        f"/api/v1/officer/documents/{document_id}/review",
        headers=officer,
        params={"status": "VERIFIED"},
    )

    assert result.status_code == 409

    with SessionLocal() as db:
        document = db.get(routes.Document, document_id)
        assert document.verification_status == "PENDING"