from fastapi.testclient import TestClient
from app.main import app
from app.db.database import SessionLocal
from app.db.models import User, Course, StudentEnrollment
from app.core.security import hash_password, create_token
import uuid

client = TestClient(app)

def auth(role):
    db = SessionLocal()
    email = f"advanced-{role}-{uuid.uuid4().hex[:8]}@example.com"
    u = User(email=email, password_hash=hash_password("StrongPass123!"), full_name=f"{role} User", role=role)
    db.add(u); db.commit(); db.refresh(u)
    token = create_token(u); uid = u.id
    db.close()
    return {"Authorization": f"Bearer {token}"}, uid

def test_unpublished_institutional_records_require_staff():
    assert client.get("/api/v1/institutional/academics?published_only=false").status_code == 403
    student, _ = auth("student")
    assert client.get("/api/v1/institutional/academics?published_only=false", headers=student).status_code == 403
    officer, _ = auth("officer")
    assert client.get("/api/v1/institutional/academics?published_only=false", headers=officer).status_code == 200

def test_faculty_must_be_assigned_before_marking_attendance():
    admin, _ = auth("admin")
    faculty, faculty_id = auth("faculty")
    student, student_id = auth("student")
    code = "ADV" + uuid.uuid4().hex[:6].upper()
    course = client.post("/api/v1/sis/courses", headers=admin, json={"code":code,"title":"Advanced Systems","published":True})
    assert course.status_code == 200
    cid = course.json()["id"]
    db = SessionLocal(); db.add(StudentEnrollment(student_user_id=student_id, course_id=cid)); db.commit(); db.close()
    payload = {"student_user_id":student_id,"course_id":cid,"class_date":"2026-11-29","status":"Present"}
    assert client.post("/api/v1/sis/attendance", headers=faculty, json=payload).status_code == 403
    assert client.post("/api/v1/sis/faculty-assignments", headers=admin, json={"faculty_user_id":faculty_id,"course_id":cid}).status_code == 200
    assert client.post("/api/v1/sis/attendance", headers=faculty, json=payload).status_code == 200

def test_parent_link_and_parent_dashboard_requires_verified_link():
    with TestClient(app):
        pass  # execute startup schema migration for an existing local test database
    admin, _ = auth("admin"); parent, parent_id = auth("parent"); student, student_id = auth("student")
    link = client.post("/api/v1/parents/links", headers=admin, json={"parent_user_id":parent_id,"student_user_id":student_id,"verified":True})
    assert link.status_code == 200
    assert client.get("/api/v1/parents/me", headers=parent).json()["linked_students"] == []
    assert client.post(f"/api/v1/parents/links/{link.json()['id']}/consent", headers=parent).status_code == 200
    assert client.post(f"/api/v1/parents/links/{link.json()['id']}/consent", headers=student).status_code == 200
    dashboard = client.get("/api/v1/parents/me", headers=parent)
    assert dashboard.status_code == 200
    assert dashboard.json()["linked_students"][0]["student"]["id"] == student_id
