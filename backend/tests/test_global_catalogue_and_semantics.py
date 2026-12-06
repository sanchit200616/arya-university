from fastapi.testclient import TestClient
from app.main import app
from app.services.semantic_retrieval import cosine, split_chunks
from app.core.security import hash_password, create_token
from app.db.database import SessionLocal, engine, Base
from sqlalchemy import inspect, text
from app.db.models import User, GlobalCourseCatalogue, GlobalCourseOffering

Base.metadata.create_all(bind=engine)
_offering_columns = {column["name"] for column in inspect(engine).get_columns("global_course_offerings")}
with engine.begin() as _connection:
    if "source_url" not in _offering_columns:
        _connection.execute(text("ALTER TABLE global_course_offerings ADD COLUMN source_url VARCHAR(1000) NOT NULL DEFAULT ''"))
    if "provider_claimed_accreditation_status" not in _offering_columns:
        _connection.execute(text("ALTER TABLE global_course_offerings ADD COLUMN provider_claimed_accreditation_status VARCHAR(100) NOT NULL DEFAULT ''"))

client = TestClient(app)

def test_global_catalogue_exposes_broad_taxonomy_and_disclaimer():
    response = client.get('/api/v1/global-catalogue/disciplines')
    assert response.status_code == 200
    body = response.json()
    assert body['subject_families'] >= 100
    assert body['verified_offerings'] == 0
    assert 'taxonomy' in body['catalogue_scope']

    search = client.get('/api/v1/global-catalogue/courses', params={'q': 'Artificial Intelligence'})
    assert search.status_code == 200
    assert any('Artificial Intelligence' in row['title'] for row in search.json()['results'])
    assert 'not an exhaustive list' in search.json()['notice']

def test_global_catalogue_filters_by_discipline_and_delivery():
    response = client.get('/api/v1/global-catalogue/courses', params={'discipline': 'Health', 'delivery': 'Online', 'limit': 100})
    assert response.status_code == 200
    assert response.json()['total'] > 0
    assert all('Health' in row['discipline'] for row in response.json()['results'])

def test_cosine_similarity_is_normalized_and_handles_zero_vectors():
    assert round(cosine([1, 0], [1, 0]), 5) == 1.0
    assert round(cosine([1, 0], [0, 1]), 5) == 0.0
    assert cosine([0, 0], [1, 0]) == 0.0
    assert cosine([1], [1, 2]) == 0.0


def test_chunking_has_overlap_and_reconstructable_coverage():
    source = " ".join(f"token{i}" for i in range(900))
    chunks = split_chunks(source, size=500, overlap=80)
    assert len(chunks) > 1
    assert all(0 < len(chunk) <= 500 for chunk in chunks)
    assert chunks[0][:100] in chunks[0]
    assert chunks[0][-60:] in chunks[1]


def test_provider_offering_submission_and_review_are_separate_from_accreditation():
    db = SessionLocal()
    email = "catalogue-review-test@example.com"
    user = db.query(User).filter_by(email=email).first()
    if user is None:
        user = User(email=email, password_hash=hash_password("StrongPass123!"), full_name="Catalogue Reviewer", role="admin")
        db.add(user); db.commit(); db.refresh(user)
    token = create_token(user)
    db.close()
    headers = {"Authorization": f"Bearer {token}"}
    code = "TEST-GLOBAL-COURSE-001"
    submit = client.post('/api/v1/admin/global-catalogue/offerings', headers=headers, json={
        "code": code, "title": "Synthetic Global Course", "discipline": "Computing",
        "country_code": "IN", "country_name": "India", "provider_name": "Synthetic Provider",
        "source_url": "https://example.org/course", "qualification_framework": "Illustrative framework",
        "qualification_level": "Level 6", "credit_value": 120, "credit_system": "Illustrative credits",
        "fee_amount": 1000, "fee_currency": "INR"
    })
    assert submit.status_code == 200, submit.text
    assert submit.json()["verified_offering"] is False
    listed = client.get("/api/v1/global-catalogue/offerings", params={"q": "Synthetic Global Course"})
    assert listed.status_code == 200 and listed.json()["total"] == 0
    self_approval = client.post(f'/api/v1/admin/global-catalogue/offerings/{code}/review', headers=headers, json={
        "decision": "approve", "evidence_url": "https://example.org/official-register", "reviewer_note": "Self-approval should be blocked"
    })
    assert self_approval.status_code == 403
    review_db = SessionLocal()
    reviewer = review_db.query(User).filter_by(email="catalogue-independent-reviewer@example.com").first()
    if reviewer is None:
        reviewer = User(email="catalogue-independent-reviewer@example.com", password_hash=hash_password("StrongPass123!"), full_name="Independent Reviewer", role="admin")
        review_db.add(reviewer); review_db.commit(); review_db.refresh(reviewer)
    reviewer_token = create_token(reviewer)
    review_db.close()
    approve = client.post(f'/api/v1/admin/global-catalogue/offerings/{code}/review', headers={"Authorization": f"Bearer {reviewer_token}"}, json={
        "decision": "approve", "evidence_url": "https://example.org/official-register", "reviewer_note": "Synthetic test evidence reviewed"
    })
    assert approve.status_code == 200, approve.text
    assert approve.json()["verified_offering"] is True
    assert approve.json()["accreditation_status"] == "unverified"
    listed_after_review = client.get("/api/v1/global-catalogue/offerings", params={"q": "Synthetic Global Course"})
    assert listed_after_review.status_code == 200 and listed_after_review.json()["total"] == 1
    row = db.query(GlobalCourseOffering).filter_by(code=code).first()
    assert row is not None and row.country_code == "IN" and row.review_status == "approved" and row.accreditation_status == "unverified"
    db.delete(row); db.commit(); db.close()


def test_offering_submission_rejects_http_source_url():
    db = SessionLocal()
    email = "catalogue-review-test@example.com"
    user = db.query(User).filter_by(email=email).first()
    token = create_token(user)
    db.close()
    response = client.post('/api/v1/admin/global-catalogue/offerings', headers={"Authorization": f"Bearer {token}"}, json={
        "code": "TEST-GLOBAL-COURSE-002", "title": "Bad URL", "discipline": "Computing",
        "country_code": "IN", "country_name": "India", "provider_name": "Synthetic Provider", "source_url": "http://example.org/course"
    })
    assert response.status_code == 422
