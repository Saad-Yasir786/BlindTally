import os
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi import APIRouter

from app.main import app

B = "/api/v1"
ROOT = Path(__file__).resolve().parent.parent


def test_health_envelope(client):
    r = client.get(B + "/health")
    d = r.json()
    assert r.status_code == 200 and d["success"] is True and d["error"] is None
    assert d["data"]["database"] is True and set(d["data"]) == {"hostname", "ip", "database"}


def test_whoami(client):
    d = client.get(B + "/whoami").json()["data"]
    assert set(d) == {"client_ip", "x_real_ip", "server_ip", "location"} and d["location"] in ("local", "remote")
    assert d["x_real_ip"] is None


def test_where_logic():
    from app.config import settings
    from app.routers.meta import where

    assert where("127.0.0.1") == where("::1") == where("::ffff:127.0.0.1") == where(settings.server_ip) == "local"
    assert where("8.8.8.8") == where("junk") == "remote"


def test_security_headers_on_every_response(client):
    for r in (client.get(B + "/health"), client.get(B + "/nope"), client.post(B + "/auth/login", json={}, headers={"origin": "http://evil.com"})):
        assert r.headers["x-content-type-options"] == "nosniff"
        assert r.headers["x-frame-options"] == "DENY"
        assert r.headers["referrer-policy"] == "no-referrer"
        assert r.headers["cache-control"] == "no-store"


def test_origin_check(client):
    body = {"email": "a@x.co", "password": "whatever-pass"}
    assert client.post(B + "/auth/login", json=body, headers={"origin": "http://evil.com"}).status_code == 403
    assert client.post(B + "/auth/login", json=body, headers={"origin": "null"}).status_code == 403
    assert client.post(B + "/auth/login", json=body, headers={"origin": "http://localhost:5173"}).status_code == 401
    assert client.post(B + "/auth/login", json=body).status_code == 401
    assert client.get(B + "/health", headers={"origin": "http://evil.com"}).status_code == 200


def test_cors(client):
    ask = lambda o: client.options(
        B + "/auth/login",
        headers={"origin": o, "access-control-request-method": "POST", "access-control-request-headers": "content-type"},
    )
    good, bad = ask("http://localhost:5173"), ask("http://evil.com")
    assert good.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert good.headers["access-control-allow-credentials"] == "true"
    assert "access-control-allow-origin" not in bad.headers
    assert client.get(B + "/health", headers={"origin": "http://localhost:5173"}).headers["access-control-allow-origin"] != "*"


def test_body_guards(client):
    url = B + "/auth/login"
    assert client.post(url, content='{"a":1}', headers={"content-type": "text/plain"}).status_code == 415
    assert client.post(url, data={"a": "1"}).status_code == 415
    assert client.post(url, json={"email": "a@x.co", "password": "x" * 20000}).status_code == 413
    assert client.post(url, content=(x for x in [b'{"a":', b"1}"]), headers={"content-type": "application/json"}).status_code == 400
    r = client.post(url, content="{x", headers={"content-type": "application/json"})
    assert r.status_code == 400 and r.json()["error"] == "body is not valid json"
    assert client.post(url, content="[1]", headers={"content-type": "application/json"}).status_code == 400


def test_errors_never_echo_input(client):
    secret = "SuperSecretValue123"
    r = client.post(B + "/auth/register", json={"email": secret, "student_id": secret, "password": secret, "x": secret})
    assert r.status_code == 400 and secret not in r.text


def test_unhandled_error_is_generic(client):
    r = APIRouter()

    @r.get("/boom")
    def boom():
        raise RuntimeError("db password is hunter2")

    app.include_router(r, prefix=B)
    res = client.get(B + "/boom")
    assert res.status_code == 500 and res.json() == {"success": False, "data": None, "error": "server error"}
    assert "hunter2" not in res.text


def run_env(code, **env):
    full = {**os.environ, **env}
    return subprocess.run([sys.executable, "-I", "-c", code], cwd=ROOT, env=full, capture_output=True, text=True)


def test_docs_only_in_dev(client):
    assert client.get("/docs").status_code == 200
    code = (
        "import sys; sys.path.insert(0, '.');"
        "from fastapi.testclient import TestClient; from app.main import app;"
        "c = TestClient(app); print([c.get(p).status_code for p in ('/docs', '/redoc', '/openapi.json')])"
    )
    r = run_env(code, ENV="prod", COOKIE_SECURE="true")
    assert "[404, 404, 404]" in r.stdout, r.stderr


@pytest.mark.parametrize(
    "env,msg",
    [
        ({"JWT_SECRET": "changeme"}, "JWT_SECRET"),
        ({"INDEX_KEY": "short"}, "INDEX_KEY"),
        ({"FERNET_KEY": "not-a-key"}, "FERNET_KEY"),
        ({"SERVER_IP": "999.1.1.1"}, "SERVER_IP"),
        ({"CORS_ORIGINS": "*"}, "CORS_ORIGINS"),
        ({"DATABASE_URL": "mysql://x"}, "DATABASE_URL"),
        ({"ENV": "prod", "COOKIE_SECURE": "false"}, "COOKIE_SECURE"),
        ({"ENV": "staging"}, "ENV"),
    ],
)
def test_bad_config_refuses_to_start(env, msg):
    r = run_env("import sys; sys.path.insert(0, '.'); import app.config", **env)
    assert r.returncode != 0 and msg in r.stderr + r.stdout


def test_duplicate_keys_refused():
    r = run_env("import sys; sys.path.insert(0, '.'); import app.config", BALLOT_KEY=os.environ["FERNET_KEY"])
    assert r.returncode != 0


@pytest.fixture
def proxied(monkeypatch):
    import dataclasses

    from app import net

    monkeypatch.setattr(net, "settings", dataclasses.replace(net.settings, trusted_proxy="testclient"))


def test_whoami_shows_real_ip_header(client):
    d = client.get(B + "/whoami", headers={"x-real-ip": "192.168.13.1"}).json()["data"]
    assert d["client_ip"] == "testclient" and d["x_real_ip"] == "192.168.13.1"
    d = client.get(B + "/whoami", headers={"x-real-ip": "junk"}).json()["data"]
    assert d["x_real_ip"] is None


def test_real_ip_ignored_without_trusted_proxy(client):
    for i in range(10):
        r = client.post(B + "/auth/register", json={}, headers={"x-real-ip": f"10.0.0.{i}"})
        assert r.status_code == 400
    r = client.post(B + "/auth/register", json={}, headers={"x-real-ip": "10.0.0.99"})
    assert r.status_code == 429


def test_rate_limit_per_real_ip_behind_proxy(client, proxied):
    for i in range(10):
        assert client.post(B + "/auth/register", json={}, headers={"x-real-ip": "10.0.0.1"}).status_code == 400
    assert client.post(B + "/auth/register", json={}, headers={"x-real-ip": "10.0.0.1"}).status_code == 429
    assert client.post(B + "/auth/register", json={}, headers={"x-real-ip": "10.0.0.2"}).status_code == 400
    assert client.post(B + "/auth/register", json={}, headers={"x-real-ip": "junk"}).status_code == 400


def test_request_log_line(client, capsys):
    client.get(B + "/health", headers={"x-real-ip": "192.168.13.1"})
    err = capsys.readouterr().err
    assert "testclient x-real-ip=192.168.13.1 GET /api/v1/health 200" in err
