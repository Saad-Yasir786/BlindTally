import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import errors
from app.config import settings
from app.net import peer, real_ip
from app.routers import admin, auth, elections, meta, voting

dev = settings.env == "dev"
MAX_BODY = 10_000

app = FastAPI(
    title="BlindTally",
    docs_url="/docs" if dev else None,
    redoc_url="/redoc" if dev else None,
    openapi_url="/openapi.json" if dev else None,
)

errors.install(app)


def blocked(request):
    if request.method not in ("POST", "PUT", "PATCH", "DELETE"):
        return None
    origin = request.headers.get("origin")
    if origin is not None and origin not in settings.origins:
        return errors.reply(403, "origin not allowed")
    if "transfer-encoding" in request.headers:
        return errors.reply(400, "bad request")
    size = request.headers.get("content-length", "0")
    if not size.isdigit():
        return errors.reply(400, "bad request")
    if int(size) > MAX_BODY:
        return errors.reply(413)
    ctype = request.headers.get("content-type", "").lower()
    if int(size) > 0 and not ctype.startswith("application/json"):
        return errors.reply(415)
    return None


@app.middleware("http")
async def guard(request, call_next):
    res = blocked(request) or await call_next(request)
    res.headers["X-Content-Type-Options"] = "nosniff"
    res.headers["X-Frame-Options"] = "DENY"
    res.headers["Referrer-Policy"] = "no-referrer"
    if request.url.path.startswith("/api/"):
        res.headers["Cache-Control"] = "no-store"
        print(f"{peer(request)} x-real-ip={real_ip(request) or '-'} {request.method} {request.url.path} {res.status_code}", file=sys.stderr, flush=True)
    return res


app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.origins),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)

app.include_router(meta.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(elections.router, prefix="/api/v1")
app.include_router(voting.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
