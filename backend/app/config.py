import ipaddress
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


@dataclass(frozen=True)
class Settings:
    env: str
    db_url: str
    server_ip: str
    origins: tuple


def get(name):
    return os.getenv(name, "").strip()


def load():
    errs = []
    env = get("ENV").lower() or "dev"
    if env not in ("dev", "prod"):
        errs.append("ENV must be dev or prod")

    db_url = get("DATABASE_URL")
    if not db_url.startswith("postgresql"):
        errs.append("DATABASE_URL must be a postgresql url")

    server_ip = get("SERVER_IP")
    try:
        ipaddress.ip_address(server_ip)
    except ValueError:
        errs.append("SERVER_IP must be a valid ip address")

    origins = tuple(o.strip() for o in get("CORS_ORIGINS").split(",") if o.strip())
    if not origins or any(o == "*" or not o.startswith(("http://", "https://")) for o in origins):
        errs.append("CORS_ORIGINS must be full origins, no wildcard")

    if errs:
        raise RuntimeError("bad configuration:\n- " + "\n- ".join(errs))

    return Settings(env, db_url, server_ip, origins)


settings = load()
