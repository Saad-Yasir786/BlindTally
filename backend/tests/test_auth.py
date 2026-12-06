import json
import time

import jwt
import pytest
from sqlalchemy import text

from app import crypto
from app.config import settings
from app.db import engine
from tests.conftest import PASSWORD

REG = "/api/v1/auth/register"
LOGIN = "/api/v1/auth/login"
GOOD = {"email": "Ann@Uni.edu ", "student_id": " bsai 25013", "password": PASSWORD}


def test_register_stores_encrypted_data(client):
    r = client.post(REG, json=GOOD)
    assert r.status_code == 201 and r.json()["data"] == {"email": "ann@uni.edu", "is_approved": False}
    with engine.begin() as c:
        row = c.execute(text("select email, role, is_approved, student_id_enc, student_id_hash, password_hash from users")).one()
    assert row.role == "user" and row.is_approved is False
    assert "BSAI25013" not in row.student_id_enc and crypto.decrypt_text(row.student_id_enc) == "BSAI25013"
    assert row.student_id_hash == crypto.blind_index("BSAI25013")
    assert row.password_hash.startswith("$2b$12$") and PASSWORD not in row.password_hash


@pytest.mark.parametrize(
    "patch",
    [
        {"password": "short"},
        {"password": "a" * 73},
        {"password": "a" * 10 + "\x00"},
        {"password": 12345678901},
        {"email": "nope"},
        {"email": ["a@b.co"]},
        {"student_id": "a b;--"},
        {"role": "admin"},
        {"is_approved": True},
    ],
)
def test_register_rejects_bad_input(client, patch):
    r = client.post(REG, json={**GOOD, **patch})
    assert r.status_code == 400 and r.json()["success"] is False
    assert "\x00" not in r.text


def test_register_duplicates_conflict(client):
    assert client.post(REG, json=GOOD).status_code == 201
    assert client.post(REG, json={**GOOD, "student_id": "OTHER1"}).status_code == 409
    assert client.post(REG, json={**GOOD, "email": "other@uni.edu"}).status_code == 409


def test_register_cannot_claim_admin_id(client):
    assert client.post(REG, json={**GOOD, "student_id": "@ADMIN"}).status_code == 400


def test_login_cookie_flags(client, make_user):
    make_user("a@x.co")
    r = client.post(LOGIN, json={"email": "A@x.co", "password": PASSWORD})
    assert r.status_code == 200
    cookie = r.headers["set-cookie"]
    assert "HttpOnly" in cookie and "SameSite=strict" in cookie and "Path=/api/v1" in cookie and "Max-Age=1200" in cookie


def test_login_errors_are_identical(client, make_user):
    make_user("a@x.co")
    wrong = client.post(LOGIN, json={"email": "a@x.co", "password": "wrong-password-1"})
    ghost = client.post(LOGIN, json={"email": "ghost@x.co", "password": "wrong-password-1"})
    longpw = client.post(LOGIN, json={"email": "a@x.co", "password": "x" * 100})
    assert wrong.status_code == ghost.status_code == longpw.status_code == 401
    assert wrong.json() == ghost.json() == longpw.json()


def test_lockout_after_five_failures(client, make_user):
    make_user("a@x.co")
    for _ in range(5):
        assert client.post(LOGIN, json={"email": "a@x.co", "password": "wrong-password-1"}).status_code == 401
    locked = client.post(LOGIN, json={"email": "a@x.co", "password": PASSWORD})
    assert locked.status_code == 401 and locked.json()["error"] == "invalid email or password"
    with engine.begin() as c:
        c.execute(text("update users set locked_until = now() - interval '1 minute'"))
    assert client.post(LOGIN, json={"email": "a@x.co", "password": PASSWORD}).status_code == 200


def test_successful_login_resets_counter(client, make_user):
    make_user("a@x.co")
    for _ in range(3):
        client.post(LOGIN, json={"email": "a@x.co", "password": "wrong-password-1"})
    assert client.post(LOGIN, json={"email": "a@x.co", "password": PASSWORD}).status_code == 200
    with engine.begin() as c:
        assert c.execute(text("select failed_attempts from users")).scalar() == 0


def test_me_needs_login_and_decrypts_id(client, make_user):
    assert client.get("/api/v1/auth/me").status_code == 401
    make_user("a@x.co", sid="BSAI25013")
    client.post(LOGIN, json={"email": "a@x.co", "password": PASSWORD})
    d = client.get("/api/v1/auth/me").json()["data"]
    assert d["student_id"] == "BSAI25013" and d["role"] == "user" and "password_hash" not in d


def test_logout_kills_old_token(client, make_user):
    make_user("a@x.co")
    client.post(LOGIN, json={"email": "a@x.co", "password": PASSWORD})
    old = client.cookies.get("bt_token", path="/api/v1")
    assert client.post("/api/v1/auth/logout").status_code == 200
    client.cookies.clear()
    client.cookies.set("bt_token", old, path="/api/v1")
    assert client.get("/api/v1/auth/me").status_code == 401


def test_logout_without_login_is_fine(client):
    assert client.post("/api/v1/auth/logout").status_code == 200


def test_change_password(client, make_user):
    make_user("a@x.co")
    client.post(LOGIN, json={"email": "a@x.co", "password": PASSWORD})
    old = client.cookies.get("bt_token", path="/api/v1")
    url = "/api/v1/auth/change-password"
    assert client.post(url, json={"current_password": "nope-nope-nope", "new_password": "brand new pass 1"}).status_code == 403
    assert client.post(url, json={"current_password": PASSWORD, "new_password": PASSWORD}).status_code == 400
    assert client.post(url, json={"current_password": PASSWORD, "new_password": "short"}).status_code == 400
    assert client.post(url, json={"current_password": PASSWORD, "new_password": "brand new pass 1"}).status_code == 200
    assert client.get("/api/v1/auth/me").status_code == 200
    client.cookies.clear()
    client.cookies.set("bt_token", old, path="/api/v1")
    assert client.get("/api/v1/auth/me").status_code == 401
    client.cookies.clear()
    assert client.post(LOGIN, json={"email": "a@x.co", "password": PASSWORD}).status_code == 401
    assert client.post(LOGIN, json={"email": "a@x.co", "password": "brand new pass 1"}).status_code == 200


def forged(payload, key, alg="HS256"):
    return jwt.encode(payload, key, algorithm=alg)


def test_bad_tokens_rejected(client, make_user):
    u = make_user("a@x.co")
    now = int(time.time())
    base = {"sub": str(u.id), "ver": 0, "iat": now, "exp": now + 600}
    tokens = [
        forged(base, "x" * 40),
        forged(base, None, "none"),
        forged(base, settings.jwt_secret, "HS384"),
        forged({**base, "exp": now - 5}, settings.jwt_secret),
        forged({k: v for k, v in base.items() if k != "ver"}, settings.jwt_secret),
        forged({**base, "ver": 5}, settings.jwt_secret),
        "abc.def.ghi",
    ]
    for t in tokens:
        client.cookies.clear()
        client.cookies.set("bt_token", t, path="/api/v1")
        assert client.get("/api/v1/auth/me").status_code == 401


def test_token_claims_and_signature_only(make_user):
    from app import security

    t = security.make_token(make_user("a@x.co"))
    h, body, _ = t.split(".")
    pad = lambda x: x + "=" * (-len(x) % 4)
    import base64

    assert json.loads(base64.urlsafe_b64decode(pad(h)))["alg"] == "HS256"
    claims = json.loads(base64.urlsafe_b64decode(pad(body)))
    assert set(claims) == {"sub", "ver", "jti", "iat", "exp"} and claims["exp"] - claims["iat"] == 1200


def test_register_rate_limited(client):
    codes = [client.post(REG, json={**GOOD, "email": f"u{i}@uni.edu", "student_id": f"ID{i:05d}"}).status_code for i in range(12)]
    assert codes[:10] == [201] * 10 and codes[10:] == [429, 429]
