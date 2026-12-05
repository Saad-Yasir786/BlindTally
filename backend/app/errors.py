from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

NAMES = {
    400: "bad request",
    401: "not logged in",
    403: "not allowed",
    404: "not found",
    405: "method not allowed",
    409: "conflict",
    413: "payload too large",
    415: "send json",
    429: "too many requests",
}


class ApiError(Exception):
    def __init__(self, status, msg=None):
        self.status = status
        self.msg = msg or NAMES.get(status, "error")


def ok(data=None):
    return {"success": True, "data": data, "error": None}


def fail(msg):
    return {"success": False, "data": None, "error": msg}


def reply(status, msg=None, headers=None):
    return JSONResponse(fail(msg or NAMES.get(status, "error")), status_code=status, headers=headers)


def field_msg(e):
    t = e.get("type", "")
    if t == "json_invalid":
        return "body is not valid json"
    loc = [p for p in e.get("loc", ()) if isinstance(p, str) and p not in ("body", "query", "path")]
    name = ".".join(loc) or "input"
    if t == "missing":
        return f"{name} is required"
    if t == "extra_forbidden":
        return f"{name} is not allowed"
    if t == "timezone_aware":
        return f"{name} needs a timezone"
    if t in ("string_too_short", "string_too_long"):
        return f"{name} has the wrong length"
    if t.startswith("bt_"):
        return f"{name} {e['msg']}"
    return f"{name} is invalid"


async def on_api_error(request: Request, exc: ApiError):
    return reply(exc.status, exc.msg)


async def on_http_error(request: Request, exc: StarletteHTTPException):
    msg = NAMES.get(exc.status_code, "error")
    return reply(exc.status_code, msg, getattr(exc, "headers", None))


async def on_validation_error(request: Request, exc: RequestValidationError):
    msgs = []
    for e in exc.errors():
        m = field_msg(e)
        if m not in msgs:
            msgs.append(m)
    return reply(400, "; ".join(msgs[:5]))


async def on_crash(request: Request, exc: Exception):
    return reply(500, "server error")


def install(app: FastAPI):
    app.add_exception_handler(ApiError, on_api_error)
    app.add_exception_handler(StarletteHTTPException, on_http_error)
    app.add_exception_handler(RequestValidationError, on_validation_error)
    app.add_exception_handler(Exception, on_crash)
