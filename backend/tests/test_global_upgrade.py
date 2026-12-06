from app.services.multilingual import expand_query, detect_language
from app.services.mfa import code_at, matching_step, new_secret
import pytest
@pytest.mark.parametrize('query,expected',[('फीस कितनी है','fees'),('matrícula','tuition'),('وثائق','documents'),('学费','fees'),('bibliothèque','library'),('admisión','admission')])
def test_concept_expansion(query,expected): assert expected in expand_query(query)
def test_no_substring_match(): assert expand_query('coffee')=='coffee'
def test_detection(): assert detect_language('प्रवेश')=='hi' and detect_language('学费')=='zh'
def test_totp_rfc_vector(): assert code_at('GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ',1)=='287082'
def test_totp_validation():
    secret=new_secret(); assert matching_step(secret,code_at(secret,100),3000)==100
    assert matching_step(secret,'abcdef',3000) is None

def test_mfa_enrollment_login_replay(monkeypatch):
    from cryptography.fernet import Fernet
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.db.database import Base
    from app.db.models import User
    from app.core.security import hash_password
    from app.api.routes import mfa_setup,mfa_confirm,login,MFAInput
    from app.schemas.api import LoginIn
    from fastapi import HTTPException
    import time
    monkeypatch.setenv('ARYA_MFA_ENCRYPTION_KEY',Fernet.generate_key().decode())
    engine=create_engine('sqlite://')
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        user=User(email='demo@example.com',full_name='Demo',password_hash=hash_password('DemoPassword123'),role='applicant')
        db.add(user);db.commit()
        secret=mfa_setup(MFAInput(password='DemoPassword123'),db,user)['secret']
        step=int(time.time())//30
        mfa_confirm(MFAInput(password='DemoPassword123',otp=code_at(secret,step-1)),db,user)
        with pytest.raises(HTTPException): login(LoginIn(email=user.email,password='DemoPassword123'),db)
        payload=LoginIn(email=user.email,password='DemoPassword123',otp=code_at(secret,step))
        assert login(payload,db).access_token
        with pytest.raises(HTTPException): login(payload,db)
