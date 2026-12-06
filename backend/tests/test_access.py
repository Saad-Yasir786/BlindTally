import pytest

B = "/api/v1"


@pytest.fixture
def actors(make_user, as_user, client, admin):
    return {
        "anon": client,
        "pending": as_user(make_user("pend@x.co", approved=False)),
        "user": as_user(make_user("u@x.co")),
        "admin": admin,
    }


MATRIX = [
    ("get", "/auth/me", None, {"anon": 401, "pending": 200, "user": 200, "admin": 200}),
    ("get", "/elections", None, {"anon": 401, "pending": 200, "user": 200, "admin": 200}),
    ("get", "/admin/users", None, {"anon": 401, "pending": 403, "user": 403, "admin": 200}),
    ("patch", "/admin/users/1/approve", None, {"anon": 401, "pending": 403, "user": 403, "admin": 200}),
    ("post", "/admin/elections", {}, {"anon": 401, "pending": 403, "user": 403, "admin": 400}),
    ("post", "/admin/elections/1/candidates", {"name": "x"}, {"anon": 401, "pending": 403, "user": 403, "admin": 404}),
    ("post", "/admin/elections/1/close", None, {"anon": 401, "pending": 403, "user": 403, "admin": 404}),
    ("post", "/elections/1/vote", {"candidate_id": 1}, {"anon": 401, "pending": 403, "user": 404, "admin": 403}),
    ("get", "/elections/1/results", None, {"anon": 401, "pending": 404, "user": 404, "admin": 404}),
]


@pytest.mark.parametrize("method,path,body,expected", MATRIX)
def test_role_matrix(actors, method, path, body, expected):
    for who, status in expected.items():
        r = getattr(actors[who], method)(B + path, **({"json": body} if body is not None else {}))
        assert r.status_code == status, (who, path, r.text)


@pytest.mark.parametrize("path", ["/elections/0", "/elections/abc", "/elections/99999999999999999999", "/elections/2147483648"])
def test_bad_ids_are_400(actors, path):
    assert actors["user"].get(B + path).status_code == 400


def test_unknown_route_and_method_use_envelope(client):
    r = client.get(B + "/nope")
    assert r.status_code == 404 and r.json() == {"success": False, "data": None, "error": "not found"}
    r = client.delete(B + "/health")
    assert r.status_code == 405 and r.json()["success"] is False


def test_role_comes_from_db_not_token(make_user, as_user, db):
    u = make_user("u@x.co")
    c = as_user(u)
    assert c.get(B + "/admin/users").status_code == 403
    u.role = "admin"
    db.commit()
    assert c.get(B + "/admin/users").status_code == 200


def test_deleted_user_token_dies(make_user, as_user, db):
    u = make_user("u@x.co")
    c = as_user(u)
    db.delete(u)
    db.commit()
    assert c.get(B + "/auth/me").status_code == 401


def test_admin_user_list_decrypts_ids(actors):
    rows = actors["admin"].get(B + "/admin/users").json()["data"]
    assert {r["email"]: r["student_id"] for r in rows}["admin@x.co"] == "@ADMIN"
    assert all("password_hash" not in r for r in rows)


def test_approval_unlocks_voting(actors, election, as_user, db):
    from app.models import User

    eid, ids = election()
    pending = actors["pending"]
    assert pending.post(f"{B}/elections/{eid}/vote", json={"candidate_id": ids[0]}).status_code == 403
    uid = db.query(User).filter_by(email="pend@x.co").one().id
    assert actors["admin"].patch(f"{B}/admin/users/{uid}/approve").status_code == 200
    assert pending.post(f"{B}/elections/{eid}/vote", json={"candidate_id": ids[0]}).status_code == 201
