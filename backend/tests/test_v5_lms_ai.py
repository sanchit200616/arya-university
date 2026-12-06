from fastapi.testclient import TestClient
from app.main import app
from app.db.database import SessionLocal
from app.db.models import User, Course, StudentEnrollment, KnowledgeArticle
from app.core.security import hash_password, create_token
import uuid

client = TestClient(app)

def account(role):
    db=SessionLocal()
    u=User(email=f"v5-{role}-{uuid.uuid4().hex[:8]}@example.com", password_hash=hash_password("StrongPass123!"), full_name=f"V5 {role}", role=role)
    db.add(u); db.commit(); db.refresh(u); token=create_token(u); uid=u.id; db.close()
    return {"Authorization":f"Bearer {token}"}, uid

def setup():
    admin,_=account("admin"); student,sid=account("student"); faculty,fid=account("faculty")
    code="V5"+uuid.uuid4().hex[:6].upper()
    res=client.post("/api/v1/sis/courses",headers=admin,json={"code":code,"title":"Learning Systems","credits":3,"published":True})
    assert res.status_code==200,res.text
    cid=res.json()["id"]
    db=SessionLocal(); db.add(StudentEnrollment(student_user_id=sid,course_id=cid,academic_term="2026-27")); db.commit(); db.close()
    res=client.post("/api/v1/sis/faculty-assignments",headers=admin,json={"faculty_user_id":fid,"course_id":cid,"academic_term":"2026-27"})
    assert res.status_code==200,res.text
    return admin,student,sid,faculty,cid

def test_assignment_submission_and_faculty_grading():
    with TestClient(app):
        admin,student,sid,faculty,cid=setup()
        created=client.post("/api/v1/lms/assignments",headers=faculty,json={"course_id":cid,"title":"Research brief","instructions":"Submit a short research brief","due_at":"2027-02-01T23:59:00","max_score":20,"published":True})
        assert created.status_code==200,created.text
        aid=created.json()["id"]
        assert client.get(f"/api/v1/lms/assignments?course_id={cid}",headers=student).json()[0]["id"]==aid
        submitted=client.post(f"/api/v1/lms/assignments/{aid}/submissions",headers=student,json={"text":"My submitted work"})
        assert submitted.status_code==200,submitted.text
        sid2=submitted.json()["id"]
        assert client.get(f"/api/v1/lms/assignments/{aid}/submissions",headers=student).json()[0]["id"]==sid2
        graded=client.post(f"/api/v1/lms/submissions/{sid2}/grade",headers=faculty,json={"score":18,"feedback":"Strong analysis"})
        assert graded.status_code==200,graded.text
        assert graded.json()["score"]==18

def test_quiz_hides_answers_and_scores_server_side():
    with TestClient(app):
        admin,student,sid,faculty,cid=setup()
        quiz=client.post("/api/v1/lms/quizzes",headers=faculty,json={"course_id":cid,"title":"Systems quiz","published":True,"questions":[{"prompt":"Which is a database?","options":["SQL","HTML","CSS"],"correct_index":0,"points":2}]})
        assert quiz.status_code==200,quiz.text
        qid=quiz.json()["id"]
        student_view=client.get(f"/api/v1/lms/quizzes/{qid}",headers=student)
        assert student_view.status_code==200
        assert "correct_index" not in student_view.json()["questions"][0]
        attempt=client.post(f"/api/v1/lms/quizzes/{qid}/attempts",headers=student,json={"answers":{"0":0}})
        assert attempt.status_code==200,attempt.text
        assert attempt.json()["score"]==2
        assert client.post(f"/api/v1/lms/quizzes/{qid}/attempts",headers=student,json={"answers":{"0":1}}).status_code==409

def test_ai_retrieval_uses_published_sources_only():
    with TestClient(app):
        db=SessionLocal()
        slug="v5-"+uuid.uuid4().hex[:10]
        db.add(KnowledgeArticle(slug=slug,title="Scholarship Application Guidance",category="Admissions",content="Applicants may submit scholarship applications with the required academic records.",published=True))
        db.add(KnowledgeArticle(slug=slug+"-draft",title="Secret Draft Scholarship",category="Internal",content="Unpublished confidential draft.",published=False))
        db.commit(); db.close()
        result=client.get("/api/v1/ai/knowledge/retrieve",params={"q":"scholarship application academic records"})
        assert result.status_code==200,result.text
        titles=[x["title"] for x in result.json()["results"]]
        assert "Scholarship Application Guidance" in titles
        assert "Secret Draft Scholarship" not in titles
