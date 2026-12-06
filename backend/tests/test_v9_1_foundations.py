from fastapi.testclient import TestClient
from app.main import app
from app.db.database import Base, engine, SessionLocal
from app.db.models import User
import uuid

Base.metadata.create_all(bind=engine)
client=TestClient(app)

def auth(role):
    email=f"v91-{role}-{uuid.uuid4().hex[:8]}@example.com"
    r=client.post("/api/v1/auth/register",json={"email":email,"password":"StrongTest!12345","full_name":"V9.1 Test"})
    assert r.status_code==200,r.text
    db=SessionLocal(); u=db.query(User).filter_by(email=email).first(); u.role=role; db.commit(); db.close()
    return {"Authorization":f"Bearer {r.json()['access_token']}"}

def test_balanced_double_entry_journal_and_reject_unbalanced():
    h=auth("admin")
    bad=client.post("/api/v1/v9.1/finance/journals",headers=h,json={"description":"bad","lines":[{"account_code":"1000","account_name":"Cash","debit":100},{"account_code":"4000","account_name":"Income","credit":90}]})
    assert bad.status_code==422
    good=client.post("/api/v1/v9.1/finance/journals",headers=h,json={"description":"Demo receipt","lines":[{"account_code":"1000","account_name":"Cash","debit":100},{"account_code":"4000","account_name":"Income","credit":100}]})
    assert good.status_code==200
    assert good.json()["total_debits"]==good.json()["total_credits"]==100

def test_budget_and_hash_linked_audit_verification():
    h=auth("admin")
    budget=client.post("/api/v1/v9.1/finance/budgets",headers=h,json={"code":"B-"+uuid.uuid4().hex[:8],"department":"Engineering","fiscal_year":"2026-27","allocated_amount":100000})
    assert budget.status_code==200
    check=client.get("/api/v1/v9.1/governance/audit/verify",headers=h)
    assert check.status_code==200 and check.json()["valid"] is True
    assert check.json()["entries_verified"]>=1

def test_invoice_requires_receipt_and_approved_purchase_order():
    requester=auth("faculty"); approver=auth("admin")
    vendor=client.post("/api/v1/v9/procurement/vendors",headers=approver,json={"name":"Demo Vendor","vendor_code":"V91-"+uuid.uuid4().hex[:8]})
    assert vendor.status_code==200
    vid=vendor.json()["id"]
    assert client.patch(f"/api/v1/v9/procurement/vendors/{vid}/status",headers=approver,json={"status":"Active"}).status_code==200
    po=client.post("/api/v1/v9/procurement/purchase-orders",headers=requester,json={"vendor_id":vid,"department":"IT","description":"Demo equipment","amount":1000})
    assert po.status_code==200
    oid=po.json()["id"]
    assert client.post(f"/api/v1/v9/procurement/purchase-orders/{oid}/decision",headers=approver,json={"decision":"approve"}).status_code==200
    invoice={"invoice_number":"INV-"+uuid.uuid4().hex[:8],"purchase_order_id":oid,"invoice_amount":500}
    assert client.post("/api/v1/v9.1/procurement/invoices",headers=approver,json=invoice).status_code==409
    receipt=client.post(f"/api/v1/v9.1/procurement/purchase-orders/{oid}/receipts",headers=approver,json={"quantity_received":1})
    assert receipt.status_code==200
    assert client.post("/api/v1/v9.1/procurement/invoices",headers=approver,json=invoice).status_code==200
