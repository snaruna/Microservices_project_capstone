from fastapi import FastAPI, HTTPException, Depends, Form
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uuid

from .database import Base, engine
from .models import User, RefreshToken
from .schemas import *
from .utils import *
from .auth import get_db, get_current_user
from .cache import cache_user, get_cached_user, blacklist_token
from .pubsub import publish_user_registered

app = FastAPI(title="Auth Service", version="1.0")
Base.metadata.create_all(bind=engine)

@app.post("/api/v1/auth/register", response_model=UserResponse, status_code=201)
def register_user(payload: UserRegister, db: Session = Depends(get_db)):
    if db.query(User).filter((User.email == payload.email) | (User.username == payload.username)).first():
        raise HTTPException(400, "Email or username already exists")

    new_user = User(
        email=payload.email,
        username=payload.username,
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    cache_user(str(new_user.id), UserResponse.from_orm(new_user).dict())
    publish_user_registered(str(new_user.id), new_user.email)

    return new_user

@app.post("/api/v1/auth/login", response_model=LoginResponse)
def login(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(401, "Invalid credentials")

    if not user.is_active:
        raise HTTPException(403, "Account inactive")

    access = create_access_token({"sub": str(user.id)})
    refresh = create_refresh_token(str(user.id))

    new_refresh = RefreshToken(
        user_id=user.id,
        token=refresh,
        expires_at=datetime.utcnow() + timedelta(seconds=REFRESH_EXPIRE)
    )
    db.add(new_refresh)
    db.commit()

    return LoginResponse(access_token=access, refresh_token=refresh)

@app.post("/api/v1/auth/refresh", response_model=LoginResponse)
def refresh_token(payload: RefreshRequest, db: Session = Depends(get_db)):
    token_entry = db.query(RefreshToken).filter(RefreshToken.token == payload.refresh_token).first()
    if not token_entry:
        raise HTTPException(401, "Invalid refresh token")

    decoded = jwt.decode(payload.refresh_token, REFRESH_SECRET)

    user_id = decoded.get("sub")
    access = create_access_token({"sub": user_id})

    return LoginResponse(access_token=access, refresh_token=payload.refresh_token)

@app.get("/api/v1/auth/me", response_model=UserResponse)
def get_profile(user=Depends(get_current_user)):
    cached = get_cached_user(str(user.id))
    if cached:
        return cached
    return UserResponse.from_orm(user)

@app.put("/api/v1/auth/profile", response_model=UserResponse)
def update_profile(payload: ProfileUpdate, user=Depends(get_current_user), db: Session = Depends(get_db)):
    if payload.email:
        user.email = payload.email
    if payload.full_name:
        user.full_name = payload.full_name
    user.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(user)
    cache_user(str(user.id), UserResponse.from_orm(user).dict())
    return user

@app.post("/api/v1/auth/logout")
def logout(payload: LogoutRequest, user=Depends(get_current_user)):
    blacklist_token(payload.refresh_token, REFRESH_EXPIRE)
    return {"message": "Successfully logged out"}