import ipaddress

from app.config import settings


def peer(request):
    return request.client.host if request.client else "unknown"


def real_ip(request):
    v = request.headers.get("x-real-ip", "").strip()
    try:
        return str(ipaddress.ip_address(v))
    except ValueError:
        return None


def client_ip(request):
    p = peer(request)
    if settings.trusted_proxy and p == settings.trusted_proxy:
        return real_ip(request) or p
    return p
