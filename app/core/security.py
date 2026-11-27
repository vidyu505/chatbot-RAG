from pwdlib import PasswordHash
import jwt
from app.core.config import settings
from datetime import datetime, timedelta, timezone

password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str :
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool :
   return password_hash.verify(plain_password, hashed_password)


def create_access_token(data: dict) -> str:
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)



