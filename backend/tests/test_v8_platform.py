from sqlalchemy import UniqueConstraint
from app.main import app
from app.db.models import CourseOutcome, CourseOutcomeResult, AdvisingPlan, WorkflowDefinition, WorkflowRun

def test_v8_routes_registered():
    paths = set(app.openapi()["paths"].keys())
    expected={
      '/api/v1/v8/obe/courses/{course_id}/outcomes',
      '/api/v1/v8/obe/outcomes/{outcome_id}/results',
      '/api/v1/v8/obe/courses/{course_id}/attainment',
      '/api/v1/v8/student/success-insights',
      '/api/v1/v8/advising/plans',
      '/api/v1/v8/advising/plans/{plan_id}',
      '/api/v1/v8/workflows/definitions',
      '/api/v1/v8/workflows/definitions/{definition_id}/start',
      '/api/v1/v8/workflows/runs',
      '/api/v1/v8/workflows/runs/{run_id}/advance',
      '/api/v1/v7/credentials/{credential_code}/revoke',
    }
    assert expected <= paths

def test_v8_models_and_database_guards():
    for model in (CourseOutcome,CourseOutcomeResult,AdvisingPlan,WorkflowDefinition,WorkflowRun):
        assert model.__tablename__ in model.metadata.tables
    constraints=[c for c in CourseOutcome.__table__.constraints if isinstance(c,UniqueConstraint)]
    assert any(tuple(x.name for x in c.columns)==('course_id','code') for c in constraints)
    constraints=[c for c in CourseOutcomeResult.__table__.constraints if isinstance(c,UniqueConstraint)]
    assert any(tuple(x.name for x in c.columns)==('outcome_id','student_user_id','assessment_ref') for c in constraints)
