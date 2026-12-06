from datetime import datetime, timedelta, timezone
import jwt
import hashlib, hmac, base64, os
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.database import get_db
from app.db.models import User

bearer = HTTPBearer(auto_error=False)

def hash_password(value: str) -> str:
    salt=os.urandom(16)
    digest=hashlib.pbkdf2_hmac("sha256", value.encode(), salt, 600000)
    return "pbkdf2$600000$"+base64.urlsafe_b64encode(salt).decode()+"$"+base64.urlsafe_b64encode(digest).decode()

def verify_password(value: str, hashed: str) -> bool:
    try:
        _, rounds, salt_b64, digest_b64=hashed.split("$")
        round_count = int(rounds)
        if not 100000 <= round_count <= 1000000:
            return False
        salt=base64.urlsafe_b64decode(salt_b64.encode()); expected=base64.urlsafe_b64decode(digest_b64.encode())
        if len(salt) != 16 or len(expected) != 32:
            return False
        actual=hashlib.pbkdf2_hmac("sha256", value.encode(), salt, round_count)
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False
def password_hash_needs_upgrade(hashed: str) -> bool:
    try:
        parts = hashed.split("$")
        return len(parts) != 4 or parts[0] != "pbkdf2" or int(parts[1]) < 600000
    except (TypeError, ValueError):
        return True

def create_token(user: User) -> str:
    payload = {"iss": "arya-university-public-demo", "aud": "arya-university-api", "sub": str(user.id), "role": user.role, "ver": int(getattr(user, "token_version", 0) or 0), "jti": base64.urlsafe_b64encode(os.urandom(18)).decode().rstrip("="), "exp": datetime.now(timezone.utc)+timedelta(minutes=settings.jwt_expire_minutes)}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)

def current_user(creds: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)) -> User:
    if not creds: raise HTTPException(status_code=401, detail="Authentication required")
    try: data = jwt.decode(creds.credentials, settings.jwt_secret, algorithms=[settings.jwt_algorithm], audience="arya-university-api", issuer="arya-university-public-demo"); uid=int(data["sub"])
    except Exception: raise HTTPException(status_code=401, detail="Invalid or expired token")
    user=db.get(User, uid)
    if not user: raise HTTPException(status_code=401, detail="User not found")
    if int(data.get("ver", 0)) != int(getattr(user, "token_version", 0) or 0): raise HTTPException(status_code=401, detail="Session revoked; sign in again")
    return user

def require_role(*roles):
    def dep(user: User = Depends(current_user)):
        if user.role not in roles: raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user
    return dep
