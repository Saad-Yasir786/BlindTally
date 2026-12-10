import ipaddress
import socket

from fastapi import APIRouter, Request

from app.config import settings
from app.db import db_alive
from app.errors import ok
from app.net import peer, real_ip

router = APIRouter()


def where(ip):
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return "remote"
    addr = getattr(addr, "ipv4_mapped", None) or addr
    return "local" if addr.is_loopback or str(addr) == settings.server_ip else "remote"


@router.get("/health")
def health():
    return ok({"hostname": socket.gethostname(), "ip": settings.server_ip, "database": db_alive()})


@router.get("/whoami")
def whoami(request: Request):
    ip = peer(request)
    return ok({"client_ip": ip, "x_real_ip": real_ip(request), "server_ip": settings.server_ip, "location": where(ip)})
