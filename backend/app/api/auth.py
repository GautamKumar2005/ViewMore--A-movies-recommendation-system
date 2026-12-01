import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.models.models import User, UserPreference
from app.schemas.schemas import (
    NeonAuthSyncRequest,
    TokenResponse,
    UserLogin,
    UserRegister,
    UserResponse,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _to_user_response(user: User) -> UserResponse:
    prefs = user.preferences
    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        profile_image=user.profile_image,
        created_at=user.created_at,
        onboarding_completed=prefs.onboarding_completed if prefs else False,
        preferred_genres=prefs.preferred_genres if prefs else [],
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    if db.query(User).filter(User.username == payload.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")

    user = User(
        username=payload.username,
        email=payload.email,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.flush()

    prefs = UserPreference(user_id=user.id, preferred_genres=[], preferred_movie_ids=[], onboarding_completed=False)
    db.add(prefs)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.email)
    return TokenResponse(access_token=token, user=_to_user_response(user))


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    token = create_access_token(user.id, user.email)
    return TokenResponse(access_token=token, user=_to_user_response(user))


@router.post("/neon-sync", response_model=TokenResponse)
def neon_auth_sync(payload: NeonAuthSyncRequest, db: Session = Depends(get_db)):
    """Syncs a Neon Better Auth authenticated user into Viewmore's users table and issues a backend JWT."""
    user = db.query(User).filter(
        (User.neon_auth_id == payload.neon_auth_id) | (User.email == payload.email)
    ).first()

    if user:
        if not user.neon_auth_id:
            user.neon_auth_id = payload.neon_auth_id
        if payload.profile_image and not user.profile_image:
            user.profile_image = payload.profile_image
        db.commit()
        db.refresh(user)
    else:
        base_username = (payload.name or payload.email.split("@")[0]).replace(" ", "_").lower()[:60]
        username = base_username
        suffix = 1
        while db.query(User).filter(User.username == username).first():
            username = f"{base_username}_{suffix}"
            suffix += 1

        user = User(
            username=username,
            email=payload.email,
            password_hash=hash_password(secrets.token_urlsafe(24)),
            profile_image=payload.profile_image,
            neon_auth_id=payload.neon_auth_id,
        )
        db.add(user)
        db.flush()
        db.add(
            UserPreference(
                user_id=user.id,
                preferred_genres=[],
                preferred_movie_ids=[],
                onboarding_completed=False,
            )
        )
        db.commit()
        db.refresh(user)

    token = create_access_token(user.id, user.email)
    return TokenResponse(access_token=token, user=_to_user_response(user))


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return _to_user_response(current_user)
