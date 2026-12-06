from sqlalchemy import UniqueConstraint
from app.db.models import LMSQuizAttempt
from app.main import app


def test_quiz_attempts_have_database_level_duplicate_guard():
    constraints = [c for c in LMSQuizAttempt.__table__.constraints if isinstance(c, UniqueConstraint)]
    assert any(tuple(column.name for column in c.columns) == ("quiz_id", "student_user_id") for c in constraints)


def test_v6_routes_are_registered():
    paths = set(app.openapi()["paths"].keys())
    assert "/api/v1/v6/student/overview" in paths
    assert "/api/v1/v6/student/calendar" in paths
    assert "/api/v1/v6/admin/operations-overview" in paths
    assert "/api/v1/v6/courses/{course_id}/learning-analytics" in paths
    assert "/api/v1/notifications/read-all" in paths
