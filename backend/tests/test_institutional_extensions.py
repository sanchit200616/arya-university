import uuid
from test_v9_platform import client, user


def auth(role="admin", label="ext"):
    email = label + "-" + uuid.uuid4().hex[:8] + "@example.com"
    return {"Authorization": "Bearer " + user(role, email)}


def test_governance_control_finding_and_evidence_closure():
    h=auth()
    control=client.post("/api/v1/institutional/governance/controls",headers=h,json={
        "control_code":"CTRL-"+uuid.uuid4().hex[:8],"domain":"Information Security","title":"Access review"
    })
    assert control.status_code==200, control.text
    cid=control.json()["id"]
    finding=client.post(f"/api/v1/institutional/governance/controls/{cid}/findings",headers=h,json={
        "severity":"High","description":"Quarterly access review evidence is incomplete"
    })
    assert finding.status_code==200, finding.text
    fid=finding.json()["id"]
    closed=client.post(f"/api/v1/institutional/governance/findings/{fid}/close",headers=h,json={
        "closure_evidence":"Access review completed and signed evidence archived."
    })
    assert closed.status_code==200 and closed.json()["status"]=="Closed"


def test_tender_bid_award_and_contract_lifecycle():
    creator=auth("officer","tender-creator")
    approver=auth("admin","tender-approver")
    vendor=client.post("/api/v1/v9/procurement/vendors",headers=approver,json={
        "name":"Tender vendor","vendor_code":"TV-"+uuid.uuid4().hex[:8]
    })
    assert vendor.status_code==200, vendor.text
    vid=vendor.json()["id"]
    assert client.patch(f"/api/v1/v9/procurement/vendors/{vid}/status",headers=approver,json={"status":"Active"}).status_code==200
    tender=client.post("/api/v1/institutional/procurement/tenders",headers=creator,json={
        "title":"Campus network equipment","scope":"Supply and install demo equipment","budget_amount":50000,"closing_date":"2027-03-31"
    })
    assert tender.status_code==200, tender.text
    tid=tender.json()["id"]
    bid=client.post(f"/api/v1/institutional/procurement/tenders/{tid}/bids",headers=creator,json={
        "vendor_id":vid,"quoted_amount":45000,"technical_score":90,"commercial_score":85
    })
    assert bid.status_code==200, bid.text
    award=client.post(f"/api/v1/institutional/procurement/tenders/{tid}/award",headers=approver,json={"bid_id":bid.json()["id"]})
    assert award.status_code==200, award.text
    contract=client.post("/api/v1/institutional/procurement/contracts",headers=approver,json={
        "vendor_id":vid,"title":"Network equipment supply","contract_value":45000,
        "start_date":"2027-04-01","end_date":"2028-03-31"
    })
    assert contract.status_code==200, contract.text


def test_ai_benchmark_telemetry_and_governance_access():
    admin=auth("admin","benchmark-admin")
    case=client.post("/api/v1/institutional/ai/benchmark-cases",headers=admin,json={
        "suite":"admissions-grounding","case_code":"CASE-"+uuid.uuid4().hex[:8],
        "question":"What documents are required?","expected_source":"admissions-policy"
    })
    assert case.status_code==200, case.text
    run=client.post("/api/v1/institutional/ai/benchmark-runs",headers=admin,json={
        "case_code":case.json()["case_code"],"answer_text":"See the cited admissions policy.",
        "citation_present":True,"grounded":True,"latency_ms":125
    })
    assert run.status_code==200, run.text
    report=client.get("/api/v1/institutional/ai/benchmark-report",headers=admin)
    assert report.status_code==200 and report.json()["runs"]>=1
    student=auth("student","benchmark-student")
    forbidden=client.get("/api/v1/institutional/ai/benchmark-report",headers=student)
    assert forbidden.status_code==403


def test_bank_line_requires_exact_journal_match():
    admin=auth()
    asset="BANK-"+uuid.uuid4().hex[:7].upper()
    rev="REV-"+uuid.uuid4().hex[:7].upper()
    for code,name,kind in [(asset,"Demo Bank","asset"),(rev,"Demo Revenue","revenue")]:
        r=client.post("/api/v1/v9.2/finance/accounts",headers=admin,json={"account_code":code,"account_name":name,"account_type":kind})
        assert r.status_code==200, r.text
    journal=client.post("/api/v1/v9.2/finance/journals",headers=admin,json={"description":"Bank receipt test","lines":[
        {"account_code":asset,"debit":2500,"credit":0},{"account_code":rev,"debit":0,"credit":2500}
    ]})
    assert journal.status_code==200, journal.text
    line=client.post("/api/v1/institutional/finance/bank-lines",headers=admin,json={
        "bank_account_code":asset,"statement_reference":"STMT-"+uuid.uuid4().hex[:8],
        "transaction_date":"2027-01-10","amount":2500,"direction":"debit"
    })
    assert line.status_code==200, line.text
    mismatch=client.post(f"/api/v1/institutional/finance/bank-lines/{line.json()['id']}/reconcile",headers=admin,json={"journal_number":"not-a-journal"})
    assert mismatch.status_code==404
    matched=client.post(f"/api/v1/institutional/finance/bank-lines/{line.json()['id']}/reconcile",headers=admin,json={"journal_number":journal.json()["journal_number"]})
    assert matched.status_code==200 and matched.json()["status"]=="Reconciled"
