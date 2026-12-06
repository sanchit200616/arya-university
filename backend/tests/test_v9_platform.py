from fastapi.testclient import TestClient
from app.main import app

from app.db.database import Base, engine
Base.metadata.create_all(bind=engine)
client = TestClient(app)

def user(role, email):
    import uuid
    email=email.replace("@", "+"+uuid.uuid4().hex[:8]+"@")
    r=client.post("/api/v1/auth/register", json={"email":email,"password":"TestPass!12345","full_name":role.title()+" User"})
    assert r.status_code == 200, r.text
    token=r.json()["access_token"]
    # Public registration is applicant-only; promote fixture user for isolated API tests.
    from app.db.database import SessionLocal
    from app.db.models import User
    db=SessionLocal(); row=db.query(User).filter_by(email=email).first(); row.role=role; db.commit(); db.close()
    return token

def test_v9_session_revocation_invalidates_existing_token():
    token=user("student","v9-session@example.com")
    headers={"Authorization":f"Bearer {token}"}
    assert client.get("/api/v1/me",headers=headers).status_code == 200
    r=client.post("/api/v1/v9/security/revoke-my-sessions",headers=headers)
    assert r.status_code == 200
    assert client.get("/api/v1/me",headers=headers).status_code == 401

def test_v9_risk_register_and_permissions():
    token=user("admin","v9-risk@example.com"); h={"Authorization":f"Bearer {token}"}
    r=client.post("/api/v1/v9/risks",headers=h,json={"title":"Demo continuity risk","domain":"Technology","likelihood":3,"impact":4,"mitigation":"Test restore procedure"})
    assert r.status_code == 200 and r.json()["risk_score"] == 12
    assert client.get("/api/v1/v9/risks",headers=h).status_code == 200

def test_v9_policy_acknowledgement_is_idempotency_guarded():
    token=user("student","v9-policy@example.com"); h={"Authorization":f"Bearer {token}"}
    payload={"version":"1.0"}
    assert client.post("/api/v1/v9/policies/acceptable-use/acknowledge",headers=h,json=payload).status_code == 200
    assert client.post("/api/v1/v9/policies/acceptable-use/acknowledge",headers=h,json=payload).status_code == 409


def test_v9_procurement_separation_of_duties():
    requester_token=user("faculty","v9-requester@example.com")
    admin_token=user("admin","v9-approver@example.com")
    rh={"Authorization":f"Bearer {requester_token}"}; ah={"Authorization":f"Bearer {admin_token}"}
    vendor=client.post("/api/v1/v9/procurement/vendors",headers=ah,json={"name":"Demo Vendor","vendor_code":"V9-TEST-"+__import__("uuid").uuid4().hex[:6]})
    assert vendor.status_code==200
    vid=vendor.json()["id"]
    assert client.patch(f"/api/v1/v9/procurement/vendors/{vid}/status",headers=ah,json={"status":"Active"}).status_code==200
    order=client.post("/api/v1/v9/procurement/purchase-orders",headers=rh,json={"vendor_id":vid,"department":"IT","description":"Demo equipment","amount":5000})
    assert order.status_code==200
    oid=order.json()["id"]
    assert client.post(f"/api/v1/v9/procurement/purchase-orders/{oid}/decision",headers=rh,json={"decision":"approve"}).status_code==403
    assert client.post(f"/api/v1/v9/procurement/purchase-orders/{oid}/decision",headers=ah,json={"decision":"approve"}).status_code==200
