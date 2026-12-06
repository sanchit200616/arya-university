
import secrets

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

TEST_EMAIL = f"test-{secrets.token_hex(8)}@example.com"
TEST_PASSWORD = "Aa1!" + secrets.token_urlsafe(24)


def token():
    r = client.post(
        "/api/v1/auth/register",
        json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
            "full_name": "Test Student",
        },
    )

    if r.status_code == 409:
        r = client.post(
            "/api/v1/auth/login",
            json={
                "email": TEST_EMAIL,
                "password": TEST_PASSWORD,
            },
        )

    return r.json()["access_token"]


def test_health():
    assert client.get("/api/v1/health").status_code == 200


def test_programmes():
    r = client.get("/api/v1/programmes")
    assert r.status_code == 200 and len(r.json()) >= 15


def test_programme_detail():
    assert client.get("/api/v1/programmes/1").status_code == 200


def test_register_login():
    assert token()


def test_eligibility():
    assert client.post(
        "/api/v1/eligibility/check",
        json={
            "programme_id": 1,
            "percentage": 92,
            "subjects": ["Physics", "Mathematics"],
            "category": "GEN",
        },
    ).json()["eligible"]


def test_auth_me():
    assert client.get(
        "/api/v1/me",
        headers={"Authorization": f"Bearer {token()}"},
    ).status_code == 200


def test_assistant():
    assert client.post(
        "/api/v1/assistant/chat",
        headers={"Authorization": f"Bearer {token()}"},
        json={
            "message": "Which engineering programmes exist?",
            "language": "en",
        },
    ).status_code == 200


def test_application_payment_documents():
    t = token()
    h = {"Authorization": f"Bearer {t}"}

    a = client.post(
        "/api/v1/applications",
        headers=h,
        json={
            "programme_id": 1,
            "academic_percentage": 92,
            "subjects": ["Physics", "Mathematics"],
        },
    )

    assert a.status_code == 200

    aid = a.json()["id"]

    p = client.post(
        f"/api/v1/applications/{aid}/payment",
        headers=h,
    )

    assert p.status_code == 200
    assert p.json()["demo_mode"] is True

    d = client.post(
        f"/api/v1/applications/{aid}/documents",
        headers=h,
        files={
            "file": (
                "marksheet.txt",
                b"demo document",
                "text/plain",
            )
        },
    )

    assert d.status_code == 200

    assert client.get(
        f"/api/v1/applications/{aid}/documents",
        headers=h,
    ).status_code == 200
