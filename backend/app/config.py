import ipaddress
import os
from dataclasses import dataclass
from pathlib import Path

from cryptography.fernet import Fernet
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

BAD = {"changeme", "change_me", "secret", "password", "default", "test", "example", "your-secret-key"}


@dataclass(frozen=True)
class Settings:
    env: str
    db_url: str
    jwt_secret: str
    fernet_key: str
    ballot_key: str
    index_key: str
    server_ip: str
    cookie_secure: bool
    origins: tuple
    trusted_proxy: str = ""


def get(name):
    return os.getenv(name, "").strip()


def check_secret(name, errs):
    v = get(name)
    if len(v) < 32 or v.lower() in BAD:
        errs.append(f"{name} must be at least 32 chars and not a placeholder")
    return v


def check_fernet(name, errs):
    v = get(name)
    try:
        Fernet(v.encode())
    except Exception:
        errs.append(f"{name} is not a valid Fernet key")
    return v


def load():
    errs = []
    env = get("ENV").lower() or "dev"
    if env not in ("dev", "prod"):
        errs.append("ENV must be dev or prod")

    db_url = get("DATABASE_URL")
    if not db_url.startswith("postgresql"):
        errs.append("DATABASE_URL must be a postgresql url")

    jwt_secret = check_secret("JWT_SECRET", errs)
    index_key = check_secret("INDEX_KEY", errs)
    fernet_key = check_fernet("FERNET_KEY", errs)
    ballot_key = check_fernet("BALLOT_KEY", errs)
    keys = [jwt_secret, index_key, fernet_key, ballot_key]
    if len(set(keys)) != len(keys):
        errs.append("JWT_SECRET, INDEX_KEY, FERNET_KEY and BALLOT_KEY must all be different")

    server_ip = get("SERVER_IP")
    try:
        ipaddress.ip_address(server_ip)
    except ValueError:
        errs.append("SERVER_IP must be a valid ip address")

    cs = get("COOKIE_SECURE").lower()
    if cs not in ("true", "false"):
        errs.append("COOKIE_SECURE must be true or false")
    if env == "prod" and cs != "true":
        errs.append("COOKIE_SECURE must be true when ENV=prod")

    origins = tuple(o.strip() for o in get("CORS_ORIGINS").split(",") if o.strip())
    if not origins or any(o == "*" or not o.startswith(("http://", "https://")) for o in origins):
        errs.append("CORS_ORIGINS must be full origins, no wildcard")

    proxy = get("TRUSTED_PROXY_IP")
    if proxy:
        try:
            ipaddress.ip_address(proxy)
        except ValueError:
            errs.append("TRUSTED_PROXY_IP must be a valid ip address")

    if errs:
        raise RuntimeError("bad configuration:\n- " + "\n- ".join(errs))

    return Settings(env, db_url, jwt_secret, fernet_key, ballot_key, index_key, server_ip, cs == "true", origins, proxy)


settings = load()
