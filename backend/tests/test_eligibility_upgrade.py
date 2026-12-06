
"""Regression tests for Arya University's preliminary eligibility rules."""

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.database import Base
from app.db.models import Programme, User, Application

from app.schemas.api import EligibilityIn, ApplicationIn

from app.services.catalogue import seed_catalogue

from app.services.eligibility import (
    evaluate,
    assessment_details,
    normalize_qualification,
    normalize_entrance,
    DEFAULT_POLICY,
)

from app.api.routes import (
    eligibility,
    application as create_application,
    application_timeline,
)


# =========================================================
# ISOLATED TEST FIXTURES
# =========================================================

@pytest.fixture
def db():
    engine = create_engine(
        "sqlite:///:memory:",
        future=True,
    )

    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        seed_catalogue(session)
        yield session

    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def cse(db):
    return db.query(Programme).filter_by(
        code="SOET-CSE"
    ).one()


@pytest.fixture
def mba(db):
    return db.query(Programme).filter_by(
        code="SOB-MBA"
    ).one()


@pytest.fixture
def applicant(db):
    user = User(
        email="eligibility-upgrade@example.com",
        password_hash="synthetic-test-hash",
        full_name="Synthetic Test Applicant",
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


# =========================================================
# TEST 01: VALID UNDERGRADUATE QUALIFICATION
# =========================================================

def test_btech_accepts_class_12(cse):
    eligible, checks, scholarship, payable = evaluate(
        cse,
        85,
        ["Physics", "Mathematics"],
        "GEN",
        qualification="10+2",
    )

    details = assessment_details(checks)

    assert eligible is True
    assert details["qualification_status"] == "PASSED"
    assert details["assessment_status"] == "PRELIMINARY"
    assert scholarship == 0
    assert payable == cse.fee_yearly


# =========================================================
# TEST 02: INSUFFICIENT PERCENTAGE
# =========================================================

def test_btech_rejects_insufficient_percentage(cse):
    eligible, checks, scholarship, payable = evaluate(
        cse,
        40,
        ["Physics", "Mathematics"],
        "GEN",
        qualification="10+2",
    )

    assert eligible is False
    assert checks[0]["status"] == "FAILED"
    assert scholarship == 0
    assert payable == cse.fee_yearly


# =========================================================
# TEST 03: MISSING MANDATORY SUBJECTS
# =========================================================

def test_btech_requires_mandatory_subjects(cse):
    eligible, checks, scholarship, payable = evaluate(
        cse,
        99,
        ["Biology"],
        "GEN",
        qualification="10+2",
    )

    subject_check = next(
        check for check in checks
        if check["rule"] == "Mandatory subjects"
    )

    assert eligible is False
    assert subject_check["status"] == "FAILED"
    assert scholarship == 0
    assert payable == cse.fee_yearly


# =========================================================
# TEST 04: MBA GRADUATION
# =========================================================

def test_mba_accepts_graduation(mba):
    eligible, checks, _, _ = evaluate(
        mba,
        85,
        [],
        "GEN",
        qualification="graduation",
    )

    assert eligible is True

    assert (
        assessment_details(checks)["qualification_status"]
        == "PASSED"
    )


# =========================================================
# TEST 05: MBA POSTGRADUATION
# =========================================================

def test_mba_accepts_postgraduation(mba):
    eligible, checks, _, _ = evaluate(
        mba,
        85,
        [],
        "GEN",
        qualification="post_graduation",
    )

    assert eligible is True

    assert (
        assessment_details(checks)["qualification_status"]
        == "PASSED"
    )


# =========================================================
# TEST 06: MBA INVALID QUALIFICATION
# =========================================================

def test_mba_rejects_class_12(mba):
    eligible, checks, scholarship, payable = evaluate(
        mba,
        99,
        [],
        "GEN",
        qualification="10+2",
    )

    details = assessment_details(checks)

    assert eligible is False
    assert details["qualification_status"] == "FAILED"
    assert details["assessment_status"] == "INELIGIBLE"
    assert scholarship == 0
    assert payable == mba.fee_yearly


# =========================================================
# TEST 07: EQUIVALENT QUALIFICATION
# =========================================================

def test_equivalent_qualification_requires_verification(cse):
    eligible, checks, _, _ = evaluate(
        cse,
        85,
        ["Physics", "Mathematics"],
        "GEN",
        qualification="equivalent",
    )

    details = assessment_details(checks)

    assert eligible is True
    assert details["qualification_status"] == "UNVERIFIED"
    assert details["assessment_status"] == "PRELIMINARY"

    assert any(
        "documentary verification" in warning.lower()
        for warning in details["warnings"]
    )


# =========================================================
# TEST 08: DIPLOMA IS NOT AUTOMATICALLY EQUIVALENT
# =========================================================

def test_diploma_is_not_automatically_equivalent(cse):
    eligible, checks, scholarship, _ = evaluate(
        cse,
        99,
        ["Physics", "Mathematics"],
        "GEN",
        qualification="diploma",
    )

    assert eligible is False
    assert scholarship == 0

    assert (
        assessment_details(checks)["qualification_status"]
        == "FAILED"
    )


# =========================================================
# TEST 09: MISSING QUALIFICATION
# =========================================================

def test_missing_qualification_remains_preliminary(cse):
    eligible, checks, _, _ = evaluate(
        cse,
        85,
        ["Physics", "Mathematics"],
        "GEN",
    )

    details = assessment_details(checks)

    assert eligible is True
    assert details["qualification_status"] == "NOT_PROVIDED"
    assert details["assessment_status"] == "PRELIMINARY"

    assert any(
        "qualification was not supplied" in warning.lower()
        for warning in details["warnings"]
    )


# =========================================================
# TEST 10: MATCHING ENTRANCE ROUTE
# =========================================================

def test_matching_entrance_route_remains_unverified(cse):
    eligible, checks, _, _ = evaluate(
        cse,
        85,
        ["Physics", "Mathematics"],
        "GEN",
        qualification="10+2",
        entrance_exam="JEE Main",
    )

    details = assessment_details(checks)

    assert eligible is True
    assert details["entrance_status"] == "UNVERIFIED"
    assert details["assessment_status"] == "PRELIMINARY"

    assert any(
        "remain unverified" in warning.lower()
        for warning in details["warnings"]
    )


# =========================================================
# TEST 11: INCORRECT ENTRANCE ROUTE
# =========================================================

def test_incorrect_entrance_route_is_rejected(cse):
    eligible, checks, scholarship, payable = evaluate(
        cse,
        99,
        ["Physics", "Mathematics"],
        "GEN",
        qualification="10+2",
        entrance_exam="CLAT",
    )

    details = assessment_details(checks)

    assert eligible is False
    assert details["entrance_status"] == "FAILED"
    assert details["assessment_status"] == "INELIGIBLE"
    assert scholarship == 0
    assert payable == cse.fee_yearly


# =========================================================
# TEST 12: MISSING ENTRANCE ROUTE
# =========================================================

def test_missing_entrance_route_generates_warning(cse):
    eligible, checks, _, _ = evaluate(
        cse,
        85,
        ["Physics", "Mathematics"],
        "GEN",
        qualification="10+2",
    )

    details = assessment_details(checks)

    assert eligible is True
    assert details["entrance_status"] == "NOT_PROVIDED"

    assert any(
        "entrance examination information" in warning.lower()
        for warning in details["warnings"]
    )


# =========================================================
# TEST 13: QUALIFICATION NORMALIZATION
# =========================================================

def test_qualification_alias_normalization():
    assert normalize_qualification("Class 12") == "10+2"
    assert normalize_qualification("CLASS XII") == "10+2"
    assert normalize_qualification("  Senior Secondary  ") == "10+2"
    assert normalize_qualification("Graduate") == "graduation"
    assert normalize_qualification("Postgraduation") == "post_graduation"
    assert normalize_qualification("Recognized equivalent") == "equivalent"
    assert normalize_qualification("") is None
    assert normalize_qualification(None) is None


# =========================================================
# TEST 14: ENTRANCE NORMALIZATION
# =========================================================

def test_entrance_alias_normalization():
    assert normalize_entrance("JEE") == "jee main"
    assert normalize_entrance(" JEE MAIN ") == "jee main"
    assert normalize_entrance("AUEE") == "auee"

    assert (
        normalize_entrance("University Entrance Test")
        == "university entrance"
    )

    assert normalize_entrance("Merit-based") == "merit"
    assert normalize_entrance("None") is None
    assert normalize_entrance("N/A") is None
    assert normalize_entrance(None) is None


# =========================================================
# TEST 15: CATEGORY RELAXATION
# =========================================================

def test_category_relaxation_is_preserved(cse):
    percentage = cse.min_percentage - 5

    eligible, checks, _, _ = evaluate(
        cse,
        percentage,
        ["Physics", "Mathematics"],
        "SC",
        policy=DEFAULT_POLICY,
        qualification="10+2",
    )

    assert eligible is True
    assert checks[0]["required"] == percentage
    assert checks[0]["status"] == "PASSED"

    general_eligible, _, _, _ = evaluate(
        cse,
        percentage,
        ["Physics", "Mathematics"],
        "GEN",
        qualification="10+2",
    )

    assert general_eligible is False


# =========================================================
# TEST 16: 50 PERCENT SCHOLARSHIP
# =========================================================

def test_highest_scholarship_tier(cse):
    eligible, checks, scholarship, payable = evaluate(
        cse,
        95,
        ["Physics", "Mathematics"],
        "GEN",
        qualification="10+2",
    )

    assert eligible is True
    assert scholarship == 50
    assert payable == round(cse.fee_yearly * 0.50)

    assert (
        assessment_details(checks)["assessment_status"]
        == "PRELIMINARY"
    )


# =========================================================
# TEST 17: 25 PERCENT SCHOLARSHIP
# =========================================================

def test_second_scholarship_tier(cse):
    eligible, _, scholarship, payable = evaluate(
        cse,
        90,
        ["Physics", "Mathematics"],
        "GEN",
        qualification="10+2",
    )

    assert eligible is True
    assert scholarship == 25
    assert payable == round(cse.fee_yearly * 0.75)


# =========================================================
# TEST 18: INELIGIBLE APPLICANT SCHOLARSHIP
# =========================================================

def test_high_marks_do_not_override_qualification(mba):
    eligible, _, scholarship, payable = evaluate(
        mba,
        99,
        [],
        "GEN",
        qualification="10+2",
    )

    assert eligible is False
    assert scholarship == 0
    assert payable == mba.fee_yearly


# =========================================================
# TEST 19: API ASSESSMENT RESPONSE
# =========================================================

def test_api_returns_preliminary_assessment(db, cse):
    result = eligibility(
        EligibilityIn(
            programme_id=cse.id,
            percentage=95,
            subjects=["Physics", "Mathematics"],
            qualification="10+2",
            entrance_exam="JEE Main",
        ),
        db,
    )

    assert result.eligible is True
    assert result.assessment_status == "PRELIMINARY"
    assert result.qualification_status == "PASSED"
    assert result.entrance_status == "UNVERIFIED"
    assert result.scholarship_percent == 50
    assert result.policy_version >= 1
    assert "preliminary" in result.explanation.lower()


# =========================================================
# TEST 20: API QUALIFICATION WARNING
# =========================================================

def test_api_returns_missing_qualification_warning(db, cse):
    result = eligibility(
        EligibilityIn(
            programme_id=cse.id,
            percentage=85,
            subjects=["Physics", "Mathematics"],
        ),
        db,
    )

    assert result.eligible is True
    assert result.qualification_status == "NOT_PROVIDED"

    assert any(
        "qualification was not supplied" in warning.lower()
        for warning in result.warnings
    )


# =========================================================
# TEST 21: API ENTRANCE WARNING
# =========================================================

def test_api_rejects_invalid_entrance_route(db, cse):
    result = eligibility(
        EligibilityIn(
            programme_id=cse.id,
            percentage=99,
            subjects=["Physics", "Mathematics"],
            qualification="10+2",
            entrance_exam="CLAT",
        ),
        db,
    )

    assert result.eligible is False
    assert result.entrance_status == "FAILED"
    assert result.assessment_status == "INELIGIBLE"
    assert result.scholarship_percent == 0
    assert result.annual_payable_tuition == cse.fee_yearly

    assert any(
        "does not match" in warning.lower()
        for warning in result.warnings
    )


# =========================================================
# TEST 22: INELIGIBLE APPLICATION SUBMISSION
# =========================================================

def test_ineligible_application_can_be_submitted(
    db,
    mba,
    applicant,
):
    result = create_application(
        ApplicationIn(
            programme_id=mba.id,
            academic_percentage=99,
            subjects=[],
            profile_data={
                "qualification": "10+2",
                "entrance_exam": "Merit",
            },
        ),
        db,
        applicant,
    )

    saved = db.query(Application).filter_by(
        id=result.id
    ).one()

    assert saved.status == "Submitted"
    assert saved.scholarship_percent == 0
    assert saved.profile_data["qualification"] == "10+2"


# =========================================================
# TEST 23: APPLICATION AUDIT METADATA
# =========================================================

def test_application_audit_records_assessment_status(
    db,
    cse,
    applicant,
):
    result = create_application(
        ApplicationIn(
            programme_id=cse.id,
            academic_percentage=95,
            subjects=["Physics", "Mathematics"],
            profile_data={
                "qualification": "10+2",
                "entrance_exam": "JEE Main",
            },
        ),
        db,
        applicant,
    )

    events = application_timeline(
        result.id,
        db,
        applicant,
    )

    event = next(
        item for item in events
        if item["event_type"] == "APPLICATION_CREATED"
    )

    details = event["details"]

    assert details["eligible_on_supplied_data"] is True
    assert details["assessment_status"] == "PRELIMINARY"
    assert details["qualification_status"] == "PASSED"
    assert details["entrance_status"] == "UNVERIFIED"
    assert details["scholarship_is_indicative"] is True
    assert details["eligibility_policy_version"] >= 1


# =========================================================
# TEST 24: HTTP INVALID PERCENTAGE VALIDATION
# =========================================================

def test_http_rejects_invalid_percentage():
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/eligibility/check",
            json={
                "programme_id": 1,
                "percentage": 101,
                "subjects": ["Physics", "Mathematics"],
                "qualification": "10+2",
            },
        )

    assert response.status_code == 422

    assert any(
        "percentage" in error["loc"]
        for error in response.json()["detail"]
    )


# =========================================================
# TEST 25: NONEXISTENT PROGRAMME
# =========================================================

def test_http_rejects_nonexistent_programme():
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/eligibility/check",
            json={
                "programme_id": 999999999,
                "percentage": 85,
                "subjects": [],
                "qualification": "10+2",
            },
        )

    assert response.status_code == 404
    assert response.json()["detail"] == "Programme not found"
