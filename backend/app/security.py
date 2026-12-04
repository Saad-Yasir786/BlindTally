import time
import uuid

import bcrypt
import jwt

from app.config import settings

COOKIE_NAME = "bt_token"
TOKEN_SECONDS = 20 * 60
COOKIE_PATH = "/api/v1"


def too_long(password):
    return len(password.encode("utf-8")) > 72


def hash_password(password):
    if too_long(password):
        raise ValueError("password is longer than 72 bytes")
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode()


def check_password(password, hashed):
    if too_long(password):
        return False
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode())
    except ValueError:
        return False


DUMMY_HASH = hash_password("dummy-password-for-timing")


def burn_time(password):
    check_password(password, DUMMY_HASH)


def make_token(user):
    now = int(time.time())
    data = {
        "sub": str(user.id),
        "ver": user.token_version,
        "jti": uuid.uuid4().hex,
        "iat": now,
        "exp": now + TOKEN_SECONDS,
    }
    return jwt.encode(data, settings.jwt_secret, algorithm="HS256")


def read_token(token):
    try:
        return jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=["HS256"],
            options={"require": ["exp", "iat", "sub", "ver"]},
        )
    except jwt.PyJWTError:
        return None


def set_cookie(response, token):
    response.set_cookie(
        COOKIE_NAME,
        token,
        max_age=TOKEN_SECONDS,
        path=COOKIE_PATH,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="strict",
    )


def clear_cookie(response):
    response.delete_cookie(
        COOKIE_NAME,
        path=COOKIE_PATH,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="strict",
    )
