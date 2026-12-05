from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Response
from sqlalchemy import case, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import security
from app.crypto import blind_index, decrypt_text, encrypt_text
from app.db import get_db
from app.deps import current_user, optional_user
from app.errors import ApiError, ok
from app.limits import limit
from app.models import User
from app.schemas import ChangePasswordIn, LoginIn, RegisterIn

router = APIRouter(prefix="/auth", tags=["auth"])

MAX_FAILS = 5
LOCK_FOR = timedelta(minutes=5)
BAD_LOGIN = "invalid email or password"


def now():
    return datetime.now(timezone.utc)


def count_fail(db, uid):
    hit = User.failed_attempts + 1 >= MAX_FAILS
    db.execute(
        update(User)
        .where(User.id == uid)
        .values(
            failed_attempts=case((hit, 0), else_=User.failed_attempts + 1),
            locked_until=case((hit, now() + LOCK_FOR), else_=User.locked_until),
        )
    )
    db.commit()


def is_locked(user):
    return user.locked_until is not None and user.locked_until > now()


@router.post("/register", status_code=201, dependencies=[Depends(limit("register", 10, 60))])
def register(body: RegisterIn, db: Session = Depends(get_db)):
    user = User(
        email=body.email,
        password_hash=security.hash_password(body.password),
        student_id_enc=encrypt_text(body.student_id),
        student_id_hash=blind_index(body.student_id),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        if getattr(e.orig, "pgcode", None) != "23505":
            raise
        raise ApiError(409, "email or student id already registered")
    return ok({"email": user.email, "is_approved": False})


@router.post("/login", dependencies=[Depends(limit("login", 20, 60))])
def login(body: LoginIn, response: Response, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email))
    if user is None or is_locked(user):
        security.burn_time(body.password)
        raise ApiError(401, BAD_LOGIN)
    if not security.check_password(body.password, user.password_hash):
        count_fail(db, user.id)
        raise ApiError(401, BAD_LOGIN)
    if user.failed_attempts or user.locked_until:
        db.execute(update(User).where(User.id == user.id).values(failed_attempts=0, locked_until=None))
        db.commit()
    security.set_cookie(response, security.make_token(user))
    return ok({"role": user.role, "is_approved": user.is_approved})


@router.post("/logout")
def logout(response: Response, db: Session = Depends(get_db), user: User = Depends(optional_user)):
    if user is not None:
        user.token_version = User.token_version + 1
        db.commit()
    security.clear_cookie(response)
    return ok()


@router.get("/me")
def me(user: User = Depends(current_user)):
    return ok(
        {
            "id": user.id,
            "email": user.email,
            "role": user.role,
            "is_approved": user.is_approved,
            "student_id": decrypt_text(user.student_id_enc),
        }
    )


@router.post("/change-password", dependencies=[Depends(limit("change", 10, 60))])
def change_password(
    body: ChangePasswordIn, response: Response, db: Session = Depends(get_db), user: User = Depends(current_user)
):
    if is_locked(user) or not security.check_password(body.current_password, user.password_hash):
        if not is_locked(user):
            count_fail(db, user.id)
        else:
            security.burn_time(body.current_password)
        raise ApiError(403, "wrong password")
    if body.new_password == body.current_password:
        raise ApiError(400, "new password must differ")
    user.password_hash = security.hash_password(body.new_password)
    user.token_version = User.token_version + 1
    user.failed_attempts = 0
    user.locked_until = None
    db.commit()
    db.refresh(user)
    security.set_cookie(response, security.make_token(user))
    return ok()
