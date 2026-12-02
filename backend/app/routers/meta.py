import socket

from fastapi import APIRouter

from app.config import settings
from app.db import db_alive
from app.errors import ok

router = APIRouter()


@router.get("/health")
def health():
    return ok({"hostname": socket.gethostname(), "ip": settings.server_ip, "database": db_alive()})
