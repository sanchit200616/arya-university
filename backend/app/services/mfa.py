"""TOTP with atomic replay prevention; secrets are encrypted with a separate configured key."""
import os, base64, hmac, hashlib, struct, time, secrets
from cryptography.fernet import Fernet
from sqlalchemy import update
from fastapi import HTTPException
from app.db.models import UserMFA

def cipher():
    key=os.environ.get('ARYA_MFA_ENCRYPTION_KEY')
    if not key: raise HTTPException(503,'MFA encryption key not configured')
    return Fernet(key.encode())

def new_secret(): return base64.b32encode(secrets.token_bytes(20)).decode()
def code_at(secret, step):
    digest=hmac.new(base64.b32decode(secret),struct.pack('>Q',step),hashlib.sha1).digest()
    offset=digest[-1]&15
    return str((struct.unpack('>I',digest[offset:offset+4])[0]&0x7fffffff)%1000000).zfill(6)
def matching_step(secret, code, now=None):
    if not isinstance(code,str) or len(code)!=6 or not code.isascii() or not code.isdigit(): return None
    step=int(time.time() if now is None else now)//30
    return next((s for s in (step,step-1,step+1) if hmac.compare_digest(code_at(secret,s),code)),None)
def consume(db,row,code):
    secret=cipher().decrypt(row.secret.encode()).decode()
    step=matching_step(secret,code)
    if step is None: return False
    result=db.execute(update(UserMFA).where(UserMFA.user_id==row.user_id,UserMFA.last_step<step).values(last_step=step))
    if result.rowcount!=1: db.rollback(); return False
    return True
