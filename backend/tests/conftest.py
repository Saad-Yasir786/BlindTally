import datetime as dt
import os
from pathlib import Path

import pytest
from dotenv import load_dotenv
from sqlalchemy import text
from sqlalchemy.engine import make_url

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

url = make_url(os.environ["DATABASE_URL"])
if not url.database.endswith("_test"):
    url = url.set(database=url.database + "_test")
os.environ["DATABASE_URL"] = url.render_as_string(hide_password=False)

from fastapi.testclient import TestClient

from app import crypto, limits, models, security
from app.db import Base, SessionLocal, engine
from app.main import app

if not engine.url.database.endswith("_test"):
    pytest.exit("refusing to run against a non test database", 2)

PASSWORD = "correct horse battery"
HASH = security.hash_password(PASSWORD)


@pytest.fixture(scope="session", autouse=True)
def tables():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield


@pytest.fixture(autouse=True)
def clean():
    with engine.begin() as c:
        c.execute(text("TRUNCATE ballots, participation, candidates, elections, users RESTART IDENTITY CASCADE"))
    limits.reset()
    yield


@pytest.fixture
def db():
    s = SessionLocal()
    yield s
    s.close()


@pytest.fixture
def make_user(db):
    def make(email, role="user", approved=True, sid=None):
        sid = sid or email.split("@")[0].upper().replace(".", "")
        u = models.User(
            email=email,
            password_hash=HASH,
            role=role,
            is_approved=approved,
            student_id_enc=crypto.encrypt_text(sid),
            student_id_hash=crypto.blind_index(sid),
        )
        db.add(u)
        db.commit()
        return u

    return make


@pytest.fixture
def client():
    return TestClient(app, raise_server_exceptions=False)


@pytest.fixture
def as_user():
    def make(user):
        c = TestClient(app, raise_server_exceptions=False)
        c.cookies.set(security.COOKIE_NAME, security.make_token(user), path=security.COOKIE_PATH)
        return c

    return make


@pytest.fixture
def admin(make_user, as_user):
    return as_user(make_user("admin@x.co", "admin", sid="@ADMIN"))


@pytest.fixture
def election(admin):
    def make(open_h=-1, close_h=5, names=("Alice", "Bob", "Zero"), title="Council"):
        now = dt.datetime.now(dt.timezone.utc)
        body = {
            "title": title,
            "open_at": (now + dt.timedelta(hours=open_h)).isoformat(),
            "close_at": (now + dt.timedelta(hours=close_h)).isoformat(),
        }
        eid = admin.post("/api/v1/admin/elections", json=body).json()["data"]["id"]
        ids = [admin.post(f"/api/v1/admin/elections/{eid}/candidates", json={"name": n}).json()["data"]["id"] for n in names]
        return eid, ids

    return make
