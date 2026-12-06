from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import pytest
from fastapi import HTTPException

from app.db.database import Base
from app.db.models import User, Application, Programme, Notification
from app.services.catalogue import seed_catalogue
from app.services.payment import create_order
from app.services.eligibility import evaluate
from app.api.routes import application_timeline, status, knowledge_search, faculty_directory, research_directory, placement_information, user_notifications, mark_notification_read


def make_db():
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    seed_catalogue(db)
    return db


def test_demo_payment_is_idempotent():
    db = make_db()
    user = User(email="idem@example.com", password_hash="x", full_name="Test")
    db.add(user); db.commit(); db.refresh(user)
    programme = db.query(Programme).first()
    app = Application(application_no="ARYA-IDEM-1", user_id=user.id, programme_id=programme.id)
    db.add(app); db.commit(); db.refresh(app)
    first = create_order(db, app)
    second = create_order(db, app)
    assert first.id == second.id
    assert db.query(__import__("app.db.models", fromlist=["Payment"]).Payment).filter_by(application_id=app.id).count() == 1
    db.close()


def test_ineligible_candidate_does_not_receive_scholarship():
    db = make_db()
    programme = db.query(Programme).filter_by(code="SOET-CSE").one()
    eligible, checks, scholarship, payable = evaluate(programme, 40, [], "GEN")
    assert eligible is False
    assert scholarship == 0
    assert payable == programme.fee_yearly
    db.close()


def test_application_timeline_records_officer_status_change():
    db = make_db()
    applicant = User(email="applicant@example.com", password_hash="x", full_name="Applicant")
    officer = User(email="officer@example.com", password_hash="x", full_name="Officer", role="officer")
    db.add_all([applicant, officer]); db.commit(); db.refresh(applicant); db.refresh(officer)
    programme = db.query(Programme).first()
    app = Application(application_no="ARYA-AUDIT-1", user_id=applicant.id, programme_id=programme.id)
    db.add(app); db.commit(); db.refresh(app)
    status(app.id, "Under Review", db, officer)
    events = application_timeline(app.id, db, applicant)
    assert len(events) == 1
    assert events[0]["event_type"] == "STATUS_CHANGED"
    assert events[0]["details"]["to"] == "Under Review"
    db.close()


def test_versioned_eligibility_policy_is_published_and_used():
    from app.db.models import EligibilityPolicy
    from app.services.eligibility import DEFAULT_POLICY
    db = make_db()
    first = EligibilityPolicy(version=1, policy=DEFAULT_POLICY, active=True)
    db.add(first); db.commit()
    first.active = False
    second = EligibilityPolicy(version=2, policy={"category_relief": {}, "scholarships": [{"minimum_percentage": 80, "percent": 10}]}, active=True)
    db.add(second); db.commit()
    active = db.query(EligibilityPolicy).filter_by(active=True).one()
    assert active.version == 2
    assert active.policy["scholarships"][0]["percent"] == 10
    db.close()


def test_document_review_status_validation_and_event():
    from app.db.models import Document, AuditEvent
    from app.api.routes import review_document
    db = make_db()
    applicant = User(email="doc-applicant@example.com", password_hash="x", full_name="Applicant")
    officer = User(email="doc-officer@example.com", password_hash="x", full_name="Officer", role="officer")
    db.add_all([applicant, officer]); db.commit(); db.refresh(applicant); db.refresh(officer)
    programme = db.query(Programme).first()
    app = Application(application_no="ARYA-DOC-1", user_id=applicant.id, programme_id=programme.id)
    db.add(app); db.commit(); db.refresh(app)
    doc = Document(
    application_id=app.id,
    filename="marksheet.pdf",
    document_type="marksheet",
    size_bytes=100,
    scan_status="CLEAN",
)
    db.add(doc); db.commit(); db.refresh(doc)
    result = review_document(doc.id, "VERIFIED", "Reviewed for demo", db, officer)
    assert result["verification_status"] == "VERIFIED"
    event = db.query(AuditEvent).filter_by(application_id=app.id).one()
    assert event.event_type == "DOCUMENT_REVIEWED"
    db.close()


def test_application_creation_does_not_award_scholarship_to_ineligible_subject_profile():
    from app.schemas.api import ApplicationIn
    from app.api.routes import application as create_application
    db = make_db()
    user = User(email="application-check@example.com", password_hash="x", full_name="Applicant")
    db.add(user); db.commit(); db.refresh(user)
    programme = db.query(Programme).filter_by(code="SOET-CSE").one()
    result = create_application(ApplicationIn(programme_id=programme.id, academic_percentage=99, subjects=["Biology"]), db, user)
    saved = db.query(Application).filter_by(id=result.id).one()
    assert saved.scholarship_percent == 0
    assert saved.status == "Submitted"
    db.close()


def test_admin_can_publish_new_policy_version():
    from app.api.routes import publish_eligibility_policy
    from app.db.models import EligibilityPolicy
    db = make_db()
    admin = User(email="policy-admin@example.com", password_hash="x", full_name="Admin", role="admin")
    db.add(admin); db.commit(); db.refresh(admin)
    result = publish_eligibility_policy({"category_relief": {"SC": 4}, "scholarships": [{"minimum_percentage": 88, "percent": 15}]}, db, admin)
    assert result["version"] == 2
    assert db.query(EligibilityPolicy).filter_by(active=True).count() == 1
    db.close()


def test_admin_can_provision_officer_account():
    from app.api.routes import create_staff
    from app.schemas.api import StaffCreateIn
    from app.core.security import verify_password
    db = make_db()
    admin = User(email="staff-admin@example.com", password_hash="x", full_name="Admin", role="admin")
    db.add(admin); db.commit(); db.refresh(admin)
    result = create_staff(StaffCreateIn(email="new-officer@example.com", password="Long_Demo_Pass_2027!", full_name="Admissions Officer", role="officer"), db, admin)
    saved = db.query(User).filter_by(email="new-officer@example.com").one()
    assert result["role"] == "officer"
    assert verify_password("Long_Demo_Pass_2027!", saved.password_hash)
    db.close()


def test_completed_demo_payment_has_receipt():
    from app.api.routes import payment_receipt
    db = make_db()
    user = User(email="receipt-applicant@example.com", password_hash="x", full_name="Receipt Applicant")
    db.add(user); db.commit(); db.refresh(user)
    programme = db.query(Programme).first()
    app = Application(application_no="ARYA-RECEIPT-1", user_id=user.id, programme_id=programme.id)
    db.add(app); db.commit(); db.refresh(app)
    create_order(db, app)
    receipt = payment_receipt(app.id, db, user)
    assert receipt["application_no"] == app.application_no
    assert "Demonstration receipt" in receipt["demo_notice"]
    db.close()


def test_knowledge_search_returns_seeded_articles():
    db = make_db()
    result = knowledge_search("application documents", db)
    assert result["items"]
    assert any("document" in item["title"].lower() or "admission" in item["title"].lower() for item in result["items"])

def test_faculty_and_research_are_explicit_demo_data():
    db = make_db()
    assert faculty_directory(db)
    assert all(item["demo"] is True for item in faculty_directory(db))
    assert research_directory(db)
    assert all(item["demo"] is True for item in research_directory(db))

def test_placement_stats_are_not_fabricated():
    db = make_db()
    result = placement_information(db)
    assert "not been published" in result["notice"].lower()
    assert all(item["value"] == "Not published" for item in result["items"])

def test_status_change_creates_applicant_notification():
    db = make_db()
    applicant = User(email="applicant2@example.com", password_hash="x", full_name="Applicant")
    officer = User(email="officer2@example.com", password_hash="x", full_name="Officer", role="officer")
    db.add_all([applicant, officer]); db.commit(); db.refresh(applicant); db.refresh(officer)
    programme = db.query(Programme).first()
    app = Application(application_no="ARYA-NOTIFY-1", user_id=applicant.id, programme_id=programme.id)
    db.add(app); db.commit(); db.refresh(app)
    status(app.id, "Under Review", db, officer)
    result = user_notifications(db, applicant)
    assert result["notifications"]
    assert "Under Review" in result["notifications"][0]["message"]

def test_notification_read_is_owner_scoped():
    db = make_db()
    applicant = User(email="applicant3@example.com", password_hash="x", full_name="Applicant")
    officer = User(email="officer3@example.com", password_hash="x", full_name="Officer", role="officer")
    db.add_all([applicant, officer]); db.commit(); db.refresh(applicant); db.refresh(officer)
    notification = Notification(user_id=applicant.id, title="Test", message="Hello")
    db.add(notification); db.commit(); db.refresh(notification)
    with pytest.raises(HTTPException) as error:
        mark_notification_read(notification.id, db, officer)
    assert error.value.status_code == 404
    assert mark_notification_read(notification.id, db, applicant)["read"] is True

def test_admin_can_publish_knowledge_article():
    from app.api.routes import create_knowledge_article
    db = make_db()
    admin = User(email="kb-admin@example.com", password_hash="x", full_name="Admin", role="admin")
    db.add(admin); db.commit(); db.refresh(admin)
    result = create_knowledge_article({"slug":"test-admissions","title":"Test admissions","category":"admissions","content":"Test article body"}, db, admin)
    assert result["published"] is True
    assert knowledge_search("test admissions", db)["items"]
@pytest.mark.parametrize(
    "scan_status",
    ["NOT_SCANNED", "ERROR", "INFECTED"],
)
def test_document_verification_requires_clean_scan(scan_status):
    from app.db.models import Document, AuditEvent
    from app.api.routes import review_document

    db = make_db()

    try:
        applicant = User(
            email="security-applicant@example.com",
            password_hash="x",
            full_name="Test Applicant",
        )

        officer = User(
            email="security-officer@example.com",
            password_hash="x",
            full_name="Test Officer",
            role="officer",
        )

        db.add_all([applicant, officer])
        db.commit()

        programme = db.query(Programme).first()

        application = Application(
            application_no="ARYA-DOC-SEC-1",
            user_id=applicant.id,
            programme_id=programme.id,
        )

        db.add(application)
        db.commit()

        document = Document(
            application_id=application.id,
            filename="synthetic.pdf",
            document_type="marksheet",
            size_bytes=100,
            scan_status=scan_status,
            verification_status="PENDING",
        )

        db.add(document)
        db.commit()

        with pytest.raises(HTTPException) as error:
            review_document(
                document.id,
                "VERIFIED",
                "Security regression test",
                db,
                officer,
            )

        assert error.value.status_code == 409

        db.refresh(document)

        assert document.verification_status == "PENDING"

        assert db.query(AuditEvent).filter_by(
            application_id=application.id,
            event_type="DOCUMENT_REVIEWED",
        ).count() == 0

        assert db.query(Notification).filter_by(
            user_id=applicant.id,
        ).count() == 0

    finally:
        db.close()