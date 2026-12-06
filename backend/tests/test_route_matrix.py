import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException, UploadFile
from io import BytesIO
from app.db.database import Base
from app.db.models import User, Programme, Application, Enquiry
from app.services.catalogue import seed_catalogue
from app.schemas.api import RegisterIn, LoginIn, EligibilityIn, ChatIn, EnquiryIn, ApplicationIn
from app.api.routes import *
from app.core.security import create_token

@pytest.fixture
def db(tmp_path, monkeypatch):
    engine=create_engine('sqlite:///:memory:', future=True)
    Base.metadata.create_all(engine); S=sessionmaker(bind=engine); s=S(); seed_catalogue(s)
    monkeypatch.setattr('app.core.config.settings.upload_dir', str(tmp_path))
    yield s; s.close()

@pytest.fixture
def users(db):
    applicant=User(email='applicant@example.com',password_hash='x',full_name='Applicant',role='applicant')
    officer=User(email='officer@example.com',password_hash='x',full_name='Officer',role='officer')
    db.add_all([applicant,officer]); db.commit(); db.refresh(applicant); db.refresh(officer); return applicant,officer

def first_programme(db): return db.query(Programme).first()
def make_app(db,user):
    p=first_programme(db); a=Application(application_no=f'ARYA-TEST-{user.id}-{db.query(Application).count()+1}',user_id=user.id,programme_id=p.id,academic_percentage=92,subjects='Physics|Mathematics',scholarship_percent=25); db.add(a); db.commit(); db.refresh(a); return a

@pytest.mark.parametrize('i',range(50))
def test_programme_out_50(i,db): assert programme_out(first_programme(db)).id==first_programme(db).id
@pytest.mark.parametrize('i',range(50))
def test_health_50(i,db): assert health(db)['status']=='ok'
@pytest.mark.parametrize('i',range(50))
def test_register_50(i,db):
    r=register(RegisterIn(email=f'reg{i}@example.com',password='Password123!',full_name=f'Applicant {i}'),db); assert r.access_token
@pytest.mark.parametrize('i',range(50))
def test_login_50(i,db):
    register(RegisterIn(email=f'login{i}@example.com',password='Password123!',full_name='Login User'),db); r=login(LoginIn(email=f'login{i}@example.com',password='Password123!'),db); assert r.access_token
@pytest.mark.parametrize('i',range(50))
def test_me_50(i,users):
    u,_=users; assert me(u)['email']==u.email
@pytest.mark.parametrize('i',range(50))
def test_programmes_50(i,db): assert len(programmes(db))>=20
@pytest.mark.parametrize('i',range(50))
def test_programme_50(i,db): assert programme(first_programme(db).id,db).id==first_programme(db).id
@pytest.mark.parametrize('i',range(50))
def test_eligibility_50(i,db):
    p=first_programme(db); r=eligibility(EligibilityIn(programme_id=p.id,percentage=60+i%41,subjects=['Physics','Mathematics']),db); assert r.eligible
@pytest.mark.parametrize('i',range(50))
def test_assistant_50(i,db,users):
    u,_=users; r=assistant(ChatIn(message=f'engineering cse {i}',language='en'),db,u); assert r.reply
@pytest.mark.parametrize('i',range(50))
def test_enquiry_50(i,db):
    r=enquiry(EnquiryIn(name=f'N{i}',email=f'n{i}@example.com',phone='0000000000',message='Need admission information'),db); assert r['id']
@pytest.mark.parametrize('i',range(50))
def test_application_50(i,db,users):
    u,_=users; p=first_programme(db); r=application(ApplicationIn(programme_id=p.id,academic_percentage=92,subjects=['Physics','Mathematics']),db,u); assert r.application_no.startswith('ARYA-2027-')
@pytest.mark.parametrize('i',range(50))
def test_my_apps_50(i,db,users):
    u,_=users; make_app(db,u); assert len(my_apps(db,u))>=1
@pytest.mark.parametrize('i',range(50))
def test_payment_50(i,db,users):
    u,_=users; a=make_app(db,u); r=payment(a.id,db,u); assert r.order_id and r.demo_mode is True
@pytest.mark.asyncio
@pytest.mark.parametrize('i',range(50))
async def test_upload_50(i,db,users):
    u,_=users; a=make_app(db,u); f=UploadFile(filename=f'doc{i}.pdf',file=BytesIO(b'%PDF-1.4\n% Synthetic Arya University document fixture\n')); r=await upload(a.id,f,db,u); assert r['status']=='PENDING'
@pytest.mark.parametrize('i',range(50))
def test_documents_50(i,db,users):
    u,_=users; a=make_app(db,u); r=documents(a.id,db,u); assert isinstance(r,list)
@pytest.mark.parametrize('i',range(50))
def test_verification_50(i,db,users):
    u,_=users; a=make_app(db,u); r=verification(a.id,db,u); assert 'document_count' in r
@pytest.mark.parametrize('i',range(50))
def test_officer_dashboard_50(i,db,users):
    _,u=users; r=officer_dashboard(db,u); assert 'applications' in r
@pytest.mark.parametrize('i',range(50))
def test_officer_apps_50(i,db,users):
    u,_=users; make_app(db,u); _,off=users; r=officer_apps(db,off); assert isinstance(r,list)
@pytest.mark.parametrize('i',range(50))
def test_status_50(i,db,users):
    u,_=users; a=make_app(db,u); _,off=users; r=status(a.id,'Under Review',db,off); assert r['status']=='Under Review'
