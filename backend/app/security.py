import hashlib, hmac, secrets, os
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .db import db
from .models import User

def hash_password(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 600000).hex()
    return f'{salt}:{digest}'
def verify_password(password, encoded):
    salt, digest = encoded.split(':')
    actual = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 600000).hex()
    return hmac.compare_digest(actual, digest)
def secret():
    key = os.environ.get('JWT_SECRET', '')
    if len(key) < 32: raise RuntimeError('JWT_SECRET must have at least 32 characters')
    return key
def token(user):
    return jwt.encode({'sub': str(user.id), 'exp': datetime.now(timezone.utc)+timedelta(hours=2)}, secret(), algorithm='HS256')
def current_user(credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer(auto_error=False)), s: Session = Depends(db)):
    try:
        if credentials is None: raise ValueError()
        claims = jwt.decode(credentials.credentials, secret(), algorithms=['HS256'], options={'require':['sub','exp']})
        user = s.get(User, int(claims['sub']))
        if user is None: raise ValueError()
        return user
    except (ValueError, jwt.InvalidTokenError):
        raise HTTPException(401, 'Требуется авторизация')
def allowed(user, club_id):
    if user.role != 'admin' and user.club_id != club_id: raise HTTPException(403, 'Нет доступа к филиалу')
def writer(user):
    if user.role not in ('admin','manager'): raise HTTPException(403, 'Нет права изменения')
