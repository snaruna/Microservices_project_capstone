from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext
import os
import uuid

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = os.getenv("SECRET_KEY", "secret")
REFRESH_SECRET = os.getenv("REFRESH_SECRET", "refreshsecret")
ALGORITHM = "HS256"
ACCESS_EXPIRE = 3600
REFRESH_EXPIRE = 60 * 60 * 24 * 30

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed)

def create_access_token(data: dict):
    to_encode = data.copy()
    to_encode["exp"] = datetime.utcnow() + timedelta(seconds=ACCESS_EXPIRE)
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(user_id: str):
    payload = {
        "sub": user_id,
        "jti": str(uuid.uuid4()),
        "exp": datetime.utcnow() + timedelta(seconds=REFRESH_EXPIRE)
    }
    return jwt.encode(payload, REFRESH_SECRET, algorithm=ALGORITHM)