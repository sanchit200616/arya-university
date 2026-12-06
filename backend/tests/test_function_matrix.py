import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.database import Base
from app.db.models import Programme, User, Application, now
from app.services.eligibility import evaluate
from app.services.assistant import reply
from app.services.catalogue import seed_catalogue, CATALOGUE
from app.services.payment import create_order
from app.core.security import hash_password, verify_password, password_hash_needs_upgrade, create_token, current_user, require_role
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

@pytest.fixture
def programme():
    return Programme(id=1, code='T', school='SOET', department='Computer Science & Engineering', name='B.Tech in Computer Science & Engineering', degree='B.Tech', duration_years=4, fee_yearly=175000, intake=60, min_percentage=60, required_subjects='Physics|Mathematics', entrance='JEE Main', specialisations='AI & Machine Learning|Full Stack Development|Gaming & Game Development|AR/VR/XR', outcomes='Industry|Research', description='Test')

@pytest.mark.parametrize('i', range(50))
def test_evaluate_valid_boundaries(i, programme):
    pct = 60 + (i % 41)
    eligible, checks, scholarship, payable = evaluate(programme, pct, ['Physics','Mathematics'], 'GEN')
    assert eligible is True
    assert checks[0]['status'] == 'PASSED'
    assert scholarship in (0,25,50)
    assert payable > 0

@pytest.mark.parametrize('i', range(50))
def test_evaluate_invalid_subject_or_percentage(i, programme):
    pct = 59 - (i % 20)
    subjects = ['Physics'] if i % 2 == 0 else ['Mathematics']
    eligible, checks, scholarship, payable = evaluate(programme, pct, subjects, 'GEN')
    assert eligible is False
    assert payable > 0
    assert scholarship in (0,25,50)

@pytest.mark.parametrize('i', range(50))
def test_evaluate_reserved_categories(i, programme):
    pct = 55 + (i % 10)
    cat = ['SC','ST','OBC-NCL'][i % 3]
    eligible, checks, *_ = evaluate(programme, pct, ['Physics','Mathematics'], cat)
    assert eligible is True
    assert checks[0]['required'] == 55

@pytest.mark.parametrize('i', range(50))
def test_assistant_general(i, programme):
    out = reply(f'hello question {i}', 'en', [programme])
    assert isinstance(out, str) and len(out) > 20
    assert 'Arya University' in out

@pytest.mark.parametrize('i', range(50))
def test_assistant_engineering(i, programme):
    out = reply(f'engineering cse ai {i}', 'en', [programme])
    assert 'engineering' in out.lower() or 'AI' in out
    assert 'Full Stack' in out

@pytest.mark.parametrize('i', range(50))
def test_assistant_admission(i, programme):
    out = reply(f'admission apply {i}', 'en', [programme])
    assert 'admission' in out.lower()
    assert 'eligibility' in out.lower()

@pytest.mark.parametrize('i', range(50))
def test_assistant_hindi(i, programme):
    out = reply(f'fees batao {i}', 'hi', [programme])
    assert 'Arya University' in out
    assert 'programmes' in out.lower()

@pytest.mark.parametrize('i', range(50))
def test_assistant_hinglish(i, programme):
    out = reply(f'fees aur admission {i}', 'hinglish', [programme])
    assert 'Arya University' in out
    assert 'help' in out.lower()

@pytest.mark.parametrize('i', range(50))
def test_assistant_fee_matching(i, programme):
    out = reply(f'fee computer {i}', 'en', [programme])
    assert '₹175,000' in out

@pytest.mark.parametrize('i', range(50))
def test_hash_password_roundtrip(i):
    raw = f'Pass_{i}_Arya!2027'
    hashed = hash_password(raw)
    assert hashed.startswith('pbkdf2$600000$')
    assert verify_password(raw, hashed) is True
    assert verify_password(raw + 'x', hashed) is False

@pytest.mark.parametrize('i', range(50))
def test_verify_password_malformed(i):
    assert verify_password(f'password{i}', 'not-a-valid-hash') is False

@pytest.mark.parametrize('i', range(50))
def test_create_token(i):
    user = User(id=i+1, email=f'user{i}@example.com', full_name=f'User {i}', role='applicant', password_hash='x')
    token = create_token(user)
    assert isinstance(token, str) and token.count('.') == 2

@pytest.mark.parametrize('i', range(50))
def test_current_user_missing_credentials(i):
    from app.db.database import SessionLocal
    try:
        current_user(None, SessionLocal())
    except HTTPException as e:
        assert e.status_code == 401
    else:
        pytest.fail('Expected authentication error')

@pytest.mark.parametrize('i', range(50))
def test_current_user_invalid_token(i):
    from app.db.database import SessionLocal
    creds = HTTPAuthorizationCredentials(scheme='Bearer', credentials=f'bad-token-{i}')
    try:
        current_user(creds, SessionLocal())
    except HTTPException as e:
        assert e.status_code == 401
    else:
        pytest.fail('Expected invalid token error')

@pytest.mark.parametrize('i', range(50))
def test_require_role_allowed(i):
    dep = require_role('officer','admin')
    user = User(id=i+1, email=f'o{i}@example.com', full_name='Officer', role='officer', password_hash='x')
    assert dep(user) is user

@pytest.mark.parametrize('i', range(50))
def test_require_role_denied(i):
    dep = require_role('officer','admin')
    user = User(id=i+1, email=f'a{i}@example.com', full_name='Applicant', role='applicant', password_hash='x')
    with pytest.raises(HTTPException) as exc:
        dep(user)
    assert exc.value.status_code == 403

@pytest.mark.parametrize('i', range(50))
def test_catalogue_integrity(i):
    assert len(CATALOGUE) >= 20
    row = CATALOGUE[i % len(CATALOGUE)]
    assert len(row) == 6
    assert all(str(v).strip() for v in row[:5])
    assert int(row[5]) > 0

@pytest.mark.parametrize('i', range(50))
def test_seed_catalogue_idempotent(i):
    engine = create_engine('sqlite:///:memory:', future=True)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    seed_catalogue(db)
    first = db.query(Programme).count()
    seed_catalogue(db)
    second = db.query(Programme).count()
    assert first == second == len(CATALOGUE)
    db.close()

@pytest.mark.parametrize('i', range(50))
def test_payment_order_demo(i):
    engine = create_engine('sqlite:///:memory:', future=True)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    p = Programme(code=f'P{i}', school='SOET', department='CSE', name='B.Tech CSE', degree='B.Tech', duration_years=4, fee_yearly=175000, intake=60, min_percentage=60, required_subjects='Physics|Mathematics', entrance='JEE', specialisations='AI', outcomes='Industry', description='x')
    u = User(email=f'u{i}@test.local', password_hash='x', full_name='U')
    db.add_all([p,u]); db.commit()
    app = Application(application_no=f'APP-{i}', user_id=u.id, programme_id=p.id)
    db.add(app); db.commit()
    pay = create_order(db, app)
    assert pay.order_id.startswith('ARYA_DEMO_')
    assert pay.amount > 0 and pay.status == 'PAID' and pay.currency == 'INR'
    assert app.payment_status == 'PAID'
    db.close()


def test_password_hash_upgrade_detection():
    assert password_hash_needs_upgrade("pbkdf2$240000$old$salt") is True
    assert password_hash_needs_upgrade("pbkdf2$600000$salt$digest") is False
    assert password_hash_needs_upgrade("malformed") is True
