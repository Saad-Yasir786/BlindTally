from typing import Annotated

from fastapi import Depends, Path, Request
from sqlalchemy.orm import Session

from app import security
from app.db import get_db
from app.errors import ApiError
from app.models import User

PathId = Annotated[int, Path(ge=1, le=2147483647)]


def find_user(request: Request, db: Session):
    token = request.cookies.get(security.COOKIE_NAME)
    if not token:
        return None
    data = security.read_token(token)
    if data is None:
        return None
    try:
        uid = int(data["sub"])
    except (TypeError, ValueError):
        return None
    user = db.get(User, uid)
    if user is None or data["ver"] != user.token_version:
        return None
    return user


def optional_user(request: Request, db: Session = Depends(get_db)):
    return find_user(request, db)


def current_user(request: Request, db: Session = Depends(get_db)):
    user = find_user(request, db)
    if user is None:
        raise ApiError(401)
    return user


def require_admin(user: User = Depends(current_user)):
    if user.role != "admin":
        raise ApiError(403, "admins only")
    return user


def require_member(user: User = Depends(current_user)):
    if user.role != "user":
        raise ApiError(403, "users only")
    return user
