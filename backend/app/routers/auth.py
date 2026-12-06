from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import COOKIE_SECURE, JWT_EXPIRE_MINUTES
from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas.auth import ChangePasswordIn, LoginIn, RegisterIn, UserOut
from app.schemas.common import ok
from app.security import create_token, decrypt, encrypt, hash_password, verify_password

router = APIRouter()

COOKIE_NAME = "token"
# Used when the email doesn't exist, so a failed login takes the same time
# either way and doesn't reveal which emails are registered.
_DUMMY_HASH = hash_password("dummy-password-for-timing")


def _user_out(user: User) -> dict:
    return UserOut(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        role=user.role,
        phone=decrypt(user.phone_encrypted),
    ).model_dump()


@router.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == payload.email)):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Email is already registered")

    user = User(
        full_name=payload.full_name,
        email=payload.email,
        password_hash=hash_password(payload.password),
        phone_encrypted=encrypt(payload.phone),
        role="user",  # never from the request: admins come only from seed_admin.py
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:  # two registrations with the same email at the same moment
        db.rollback()
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Email is already registered")
    db.refresh(user)
    return ok(_user_out(user))


@router.post("/auth/login")
def login(payload: LoginIn, response: Response, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email))
    password_ok = verify_password(
        payload.password, user.password_hash if user else _DUMMY_HASH
    )
    if user is None or not password_ok:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")

    response.set_cookie(
        key=COOKIE_NAME,
        value=create_token(user.id, user.role),
        httponly=True,           # JavaScript can't read it
        secure=COOKIE_SECURE,    # false until HTTPS in Phase 3
        samesite="strict",       # not sent on cross-site requests
        path="/",
        max_age=JWT_EXPIRE_MINUTES * 60,
    )
    return ok(_user_out(user))


@router.post("/auth/logout")
def logout(response: Response):
    # Same flags as set_cookie, or browsers may not clear it.
    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict",
    )
    return ok({"message": "Logged out"})


@router.get("/auth/me")
def me(user: User = Depends(get_current_user)):
    return ok(_user_out(user))


@router.put("/auth/change-password")
def change_password(
    payload: ChangePasswordIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.old_password, user.password_hash):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Current password is incorrect")
    if payload.old_password == payload.new_password:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "New password must be different")

    user.password_hash = hash_password(payload.new_password)
    db.commit()
    return ok({"message": "Password changed"})
