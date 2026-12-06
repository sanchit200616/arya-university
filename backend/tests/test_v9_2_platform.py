from test_v9_platform import client, user
from app.db.database import SessionLocal
from app.db.models import ProcurementVendor
import uuid


def test_v92_chart_accounts_controlled_journal_and_trial_balance():
    token=user("admin","v92-finance@example.com"); h={"Authorization":f"Bearer {token}"}
    assets="A-"+uuid.uuid4().hex[:8].upper(); revenue="R-"+uuid.uuid4().hex[:8].upper()
    a=client.post("/api/v1/v9.2/finance/accounts",headers=h,json={"account_code":assets,"account_name":"Demo Cash","account_type":"asset"})
    r=client.post("/api/v1/v9.2/finance/accounts",headers=h,json={"account_code":revenue,"account_name":"Demo Revenue","account_type":"revenue"})
    assert a.status_code==200 and r.status_code==200
    bad=client.post("/api/v1/v9.2/finance/journals",headers=h,json={"description":"Bad journal","lines":[{"account_code":assets,"debit":100,"credit":0},{"account_code":revenue,"debit":0,"credit":99}]})
    assert bad.status_code==422
    good=client.post("/api/v1/v9.2/finance/journals",headers=h,json={"description":"Balanced demo journal","lines":[{"account_code":assets,"debit":100.25,"credit":0},{"account_code":revenue,"debit":0,"credit":100.25}]})
    assert good.status_code==200
    tb=client.get("/api/v1/v9.2/finance/trial-balance",headers=h)
    assert tb.status_code==200 and tb.json()["balanced"] is True, tb.json()


def test_v92_procurement_quantity_and_invoice_controls():
    requester=user("faculty","v92-requester@example.com")
    approver=user("admin","v92-approver@example.com")
    rh={"Authorization":f"Bearer {requester}"}; ah={"Authorization":f"Bearer {approver}"}
    code="V92-"+uuid.uuid4().hex[:8]
    vendor=client.post("/api/v1/v9/procurement/vendors",headers=ah,json={"name":"Demo vendor","vendor_code":code})
    assert vendor.status_code==200
    vid=vendor.json()["id"]
    assert client.patch(f"/api/v1/v9/procurement/vendors/{vid}/status",headers=ah,json={"status":"Active"}).status_code==200
    po=client.post("/api/v1/v9/procurement/purchase-orders",headers=rh,json={"vendor_id":vid,"department":"IT","description":"Demo devices","amount":1000,"ordered_quantity":5})
    assert po.status_code==200
    oid=po.json()["id"]
    assert client.post(f"/api/v1/v9/procurement/purchase-orders/{oid}/decision",headers=ah,json={"decision":"approve"}).status_code==200
    assert client.post(f"/api/v1/v9.1/procurement/purchase-orders/{oid}/receipts",headers=ah,json={"quantity_received":6}).status_code==409
    assert client.post(f"/api/v1/v9.1/procurement/purchase-orders/{oid}/receipts",headers=ah,json={"quantity_received":3}).status_code==200
    assert client.post("/api/v1/v9.1/procurement/invoices",headers=ah,json={"purchase_order_id":oid,"invoice_number":"INV-"+uuid.uuid4().hex[:8],"invoice_amount":500}).status_code==409
    assert client.post(f"/api/v1/v9.1/procurement/purchase-orders/{oid}/receipts",headers=ah,json={"quantity_received":2}).status_code==200
    assert client.post("/api/v1/v9.1/procurement/invoices",headers=ah,json={"purchase_order_id":oid,"invoice_number":"INV-"+uuid.uuid4().hex[:8],"invoice_amount":1001}).status_code==422
    assert client.post("/api/v1/v9.1/procurement/invoices",headers=ah,json={"purchase_order_id":oid,"invoice_number":"INV-"+uuid.uuid4().hex[:8],"invoice_amount":1000}).status_code==200


def test_v92_ai_retrieval_requires_authorized_user_and_logs_hash_only():
    token=user("faculty","v92-ai@example.com"); h={"Authorization":f"Bearer {token}"}
    result=client.get("/api/v1/v9.2/ai/retrieve",headers=h,params={"q":"admissions application documents"})
    assert result.status_code==200
    assert result.json()["retrieval_version"]=="hybrid-v1"
    assert result.json()["results"]
    assert "query_hash" not in str(result.json())
    metrics=user("admin","v92-ai-admin@example.com")
    m=client.get("/api/v1/v9.2/ai/retrieval-metrics",headers={"Authorization":f"Bearer {metrics}"})
    assert m.status_code==200 and m.json()["raw_queries_stored"] is False


def test_institutional_invoice_approval_payment_and_ledger_reports():
    requester=user("faculty","institutional-requester@example.com")
    approver=user("admin","institutional-approver@example.com")
    rh={"Authorization":f"Bearer {requester}"}; ah={"Authorization":f"Bearer {approver}"}
    code="PAY-"+uuid.uuid4().hex[:8]
    vendor=client.post("/api/v1/v9/procurement/vendors",headers=ah,json={"name":"Payment Demo Vendor","vendor_code":code})
    assert vendor.status_code==200
    vid=vendor.json()["id"]
    assert client.patch(f"/api/v1/v9/procurement/vendors/{vid}/status",headers=ah,json={"status":"Active"}).status_code==200
    po=client.post("/api/v1/v9/procurement/purchase-orders",headers=rh,json={"vendor_id":vid,"department":"IT","description":"Demo service","amount":1200,"ordered_quantity":2})
    oid=po.json()["id"]
    assert client.post(f"/api/v1/v9/procurement/purchase-orders/{oid}/decision",headers=ah,json={"decision":"approve"}).status_code==200
    assert client.post(f"/api/v1/v9.1/procurement/purchase-orders/{oid}/receipts",headers=ah,json={"quantity_received":2}).status_code==200
    inv=client.post("/api/v1/v9.1/procurement/invoices",headers=ah,json={"purchase_order_id":oid,"invoice_number":"PAYINV-"+uuid.uuid4().hex[:8],"invoice_amount":1200})
    assert inv.status_code==200, inv.text
    iid=inv.json()["id"]
    assert client.post(f"/api/v1/institutional/procurement/invoices/{iid}/payments",headers=ah,json={"payment_reference":"PREMATURE-"+uuid.uuid4().hex[:6],"amount":100}).status_code==409
    approved=client.post(f"/api/v1/institutional/procurement/invoices/{iid}/decision",headers=ah,json={"decision":"approve"})
    assert approved.status_code==200 and approved.json()["status"]=="Approved"
    first=client.post(f"/api/v1/institutional/procurement/invoices/{iid}/payments",headers=ah,json={"payment_reference":"PAYREF-"+uuid.uuid4().hex[:8],"amount":500})
    assert first.status_code==200 and first.json()["invoice_status"]=="Partially Paid"
    over=client.post(f"/api/v1/institutional/procurement/invoices/{iid}/payments",headers=ah,json={"payment_reference":"PAYREF-"+uuid.uuid4().hex[:8],"amount":701})
    assert over.status_code==409
    last=client.post(f"/api/v1/institutional/procurement/invoices/{iid}/payments",headers=ah,json={"payment_reference":"PAYREF-"+uuid.uuid4().hex[:8],"amount":700})
    assert last.status_code==200 and last.json()["invoice_status"]=="Paid"
    payments=client.get("/api/v1/institutional/procurement/payments",headers=ah)
    assert payments.status_code==200 and len(payments.json())>=2

    account_code="EXP-"+uuid.uuid4().hex[:6].upper()
    acct=client.post("/api/v1/v9.2/finance/accounts",headers=ah,json={"account_code":account_code,"account_name":"Demo Expense","account_type":"expense"})
    assert acct.status_code==200
    ledger=client.get("/api/v1/institutional/finance/general-ledger",headers=ah,params={"account_code":account_code})
    assert ledger.status_code==200 and ledger.json()["entries"]==[]
    statement=client.get("/api/v1/institutional/finance/income-statement",headers=ah,params={"fiscal_year":2026})
    assert statement.status_code==200 and "surplus_or_deficit" in statement.json()
