from app.main import app
from app.db.models import (WorkflowRequest, ResearchGrant, AccreditationEvidence, HostelRoom,
    HostelAllocation, TransportRoute, FacilityBooking, FacultyLeaveRequest,
    EmployerOpportunity, OpportunityApplication, DigitalCredential)

def test_v7_routes_are_registered():
    paths = set(app.openapi()["paths"].keys())
    expected={
      '/api/v1/v7/workflows','/api/v1/v7/research/grants','/api/v1/v7/quality/evidence',
      '/api/v1/v7/campus/hostel/rooms','/api/v1/v7/campus/hostel/allocate',
      '/api/v1/v7/campus/transport/routes','/api/v1/v7/campus/facilities/bookings',
      '/api/v1/v7/faculty/leave','/api/v1/v7/careers/opportunities',
      '/api/v1/v7/credentials/issue','/api/v1/v7/credentials/verify/{credential_code}',
      '/api/v1/v7/admin/command-centre'}
    assert expected <= paths

def test_v7_models_are_registered():
    expected=[WorkflowRequest,ResearchGrant,AccreditationEvidence,HostelRoom,HostelAllocation,
      TransportRoute,FacilityBooking,FacultyLeaveRequest,EmployerOpportunity,
      OpportunityApplication,DigitalCredential]
    assert all(x.__tablename__ in x.metadata.tables for x in expected)

def test_v7_application_and_room_capacity_constraints_exist():
    assert any(c.name=='uq_opportunity_student' for c in OpportunityApplication.__table__.constraints)
    assert any(c.name=='uq_hostel_room' for c in HostelRoom.__table__.constraints)
