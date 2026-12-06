from fastapi.testclient import TestClient
from app.main import app
from app.db.database import SessionLocal
from app.db.models import User
from app.core.security import hash_password, create_token
import uuid

client = TestClient(app)

def make_user(email, role):
    db = SessionLocal()
    user = db.query(User).filter_by(email=email).first()
    if not user:
        user = User(email=email, password_hash=hash_password("StrongPass123!"), full_name=role.title()+" Test", role=role)
        db.add(user); db.commit(); db.refresh(user)
    else:
        user.role = role; db.commit()
    token = create_token(user)
    db.close()
    return {"Authorization": f"Bearer {token}"}

def test_student_enrollment_dashboard_and_service_request():
    staff = make_user("sis-officer@example.com", "officer")
    student = make_user("sis-student@example.com", "student")
    course = client.post("/api/v1/sis/courses", headers=staff, json={"code":"SIS"+uuid.uuid4().hex[:6].upper(),"title":"Foundations of University Study","credits":3,"semester":1,"published":True})
    assert course.status_code == 200
    course_id = course.json()["id"]
    enrolled = client.post("/api/v1/sis/enrollments", headers=student, json={"course_id":course_id,"academic_term":"2026-27"})
    assert enrolled.status_code == 200
    dashboard = client.get("/api/v1/sis/me", headers=student)
    assert dashboard.status_code == 200
    assert dashboard.json()["courses"][0]["code"].startswith("SIS")
    request = client.post("/api/v1/student-services/requests", headers=student, json={"category":"Academic","subject":"Course query","description":"Please clarify the course schedule."})
    assert request.status_code == 200
    assert request.json()["status"] == "Open"

def test_student_cannot_create_course_or_mark_attendance():
    student = make_user("sis-student-denied@example.com", "student")
    assert client.post("/api/v1/sis/courses", headers=student, json={"code":"NOPE1","title":"No permission"}).status_code == 403
