from fastapi.testclient import TestClient
from app.main import app
from app.db.database import SessionLocal
from app.db.models import User, Course, StudentEnrollment
from app.core.security import hash_password, create_token
import uuid

client = TestClient(app)

def account(role):
    db=SessionLocal(); u=User(email=f"v4-{role}-{uuid.uuid4().hex[:8]}@example.com", password_hash=hash_password("StrongPass123!"), full_name=f"V4 {role}", role=role)
    db.add(u); db.commit(); db.refresh(u); token=create_token(u); uid=u.id; db.close()
    return {"Authorization":f"Bearer {token}"}, uid

def setup_course():
    admin,_=account("admin"); student,student_id=account("student"); faculty,faculty_id=account("faculty")
    code="V4"+uuid.uuid4().hex[:6].upper()
    created=client.post("/api/v1/sis/courses",headers=admin,json={"code":code,"title":"Academic ERP Systems","credits":4,"published":True})
    assert created.status_code==200, created.text
    cid=created.json()["id"]
    db=SessionLocal(); db.add(StudentEnrollment(student_user_id=student_id,course_id=cid,academic_term="2026-27")); db.commit(); db.close()
    assigned=client.post("/api/v1/sis/faculty-assignments",headers=admin,json={"faculty_user_id":faculty_id,"course_id":cid,"academic_term":"2026-27"})
    assert assigned.status_code==200, assigned.text
    return admin,student,student_id,faculty,cid

def test_exam_schedule_student_scope_and_room_conflict():
    with TestClient(app):
        admin,student,student_id,faculty,cid=setup_course()
        payload={"course_id":cid,"exam_name":"End Semester Examination","exam_date":"2027-01-15","start_time":"09:00","end_time":"12:00","room":"A-"+uuid.uuid4().hex[:6],"academic_term":"2026-27"}
        created=client.post("/api/v1/sis/exams",headers=admin,json=payload)
        assert created.status_code==200, created.text
        assert len(client.get("/api/v1/sis/exams",headers=student).json())==1
        conflict={**payload,"course_id":cid,"exam_name":"Conflicting Examination","start_time":"11:00","end_time":"13:00"}
        assert client.post("/api/v1/sis/exams",headers=admin,json=conflict).status_code==409

def test_final_grade_publication_transcript_and_degree_audit():
    with TestClient(app):
        admin,student,student_id,faculty,cid=setup_course()
        payload={"student_user_id":student_id,"course_id":cid,"academic_term":"2026-27","total_score":86,"maximum_score":100}
        recorded=client.post("/api/v1/sis/final-grades",headers=faculty,json=payload)
        assert recorded.status_code==200, recorded.text
        grade_id=recorded.json()["id"]
        assert client.get("/api/v1/sis/transcript",headers=student).json()["records"]==[]
        assert client.post(f"/api/v1/sis/final-grades/{grade_id}/publish",headers=faculty).status_code==200
        transcript=client.get("/api/v1/sis/transcript",headers=student)
        assert transcript.status_code==200
        assert transcript.json()["records"][0]["letter_grade"]=="A+"
        assert transcript.json()["summary"]["credits_earned"]==4
        audit=client.get("/api/v1/sis/degree-audit?required_credits=4",headers=student)
        assert audit.status_code==200
        assert audit.json()["credits_earned"]==4
        assert client.get(f"/api/v1/sis/transcript?student_user_id={student_id+100000}",headers=student).status_code==403

def test_published_grade_correction_requires_admin_and_reason():
    with TestClient(app):
        admin,student,student_id,faculty,cid=setup_course()
        payload={"student_user_id":student_id,"course_id":cid,"academic_term":"2026-27","total_score":75,"maximum_score":100}
        recorded=client.post("/api/v1/sis/final-grades",headers=faculty,json=payload)
        assert recorded.status_code==200, recorded.text
        grade_id=recorded.json()["id"]
        assert client.post(f"/api/v1/sis/final-grades/{grade_id}/publish",headers=faculty).status_code==200
        assert client.post(f"/api/v1/sis/final-grades/{grade_id}/correct",headers=faculty,json={"total_score":80,"reason":"Faculty requested correction"}).status_code==403
        assert client.post(f"/api/v1/sis/final-grades/{grade_id}/correct",headers=admin,json={"total_score":80,"reason":"Approved moderation correction"}).status_code==200
