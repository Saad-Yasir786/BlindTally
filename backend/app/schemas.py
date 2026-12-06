import re
from datetime import datetime, timezone
from typing import Annotated

from pydantic import AwareDatetime, BaseModel, ConfigDict, EmailStr, Field, StrictInt, StringConstraints, field_validator
from pydantic_core import PydanticCustomError

from app.crypto import clean_student_id
from app.security import too_long

ID_RE = re.compile(r"^[A-Z0-9-]{4,20}$")


def bad(code, msg):
    return PydanticCustomError("bt_" + code, msg)


def strong(v):
    if len(v) < 10:
        raise bad("short", "must be at least 10 characters")
    if too_long(v):
        raise bad("long", "must be at most 72 bytes")
    if "\x00" in v:
        raise bad("nul", "has invalid characters")
    return v


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Email(Strict):
    email: EmailStr

    @field_validator("email", mode="before")
    @classmethod
    def trim(cls, v):
        return v.strip() if isinstance(v, str) else v

    @field_validator("email", mode="after")
    @classmethod
    def lower(cls, v):
        return v.lower()


class NewAccount(Email):
    password: str = Field(max_length=128)

    @field_validator("password")
    @classmethod
    def check_password(cls, v):
        return strong(v)


class RegisterIn(NewAccount):
    student_id: str

    @field_validator("student_id", mode="before")
    @classmethod
    def clean(cls, v):
        return clean_student_id(v) if isinstance(v, str) else v

    @field_validator("student_id")
    @classmethod
    def check_id(cls, v):
        if not ID_RE.match(v):
            raise bad("id", "must be 4 to 20 letters, digits or dashes")
        return v


class LoginIn(Email):
    password: str = Field(min_length=1, max_length=128)


class ChangePasswordIn(Strict):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(max_length=128)

    @field_validator("new_password")
    @classmethod
    def check_new(cls, v):
        return strong(v)


def clean_text(v, keep=""):
    for c in v:
        if (ord(c) < 32 and c not in keep) or ord(c) == 127:
            raise bad("ctrl", "has invalid characters")
    return v


Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=120)]
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Note = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]


class ElectionIn(Strict):
    title: Title
    description: Note | None = None
    open_at: AwareDatetime
    close_at: AwareDatetime

    @field_validator("open_at", "close_at", mode="before")
    @classmethod
    def text_only(cls, v):
        if not isinstance(v, str):
            raise bad("date", "must be an ISO date string")
        return v

    @field_validator("title")
    @classmethod
    def check_title(cls, v):
        return clean_text(v)

    @field_validator("description")
    @classmethod
    def check_description(cls, v):
        return clean_text(v, "\n\r\t") if v is not None else v

    @field_validator("open_at")
    @classmethod
    def check_open(cls, v):
        if v.year < 2000:
            raise bad("old", "is too far in the past")
        return v

    @field_validator("close_at")
    @classmethod
    def check_close(cls, v, info):
        if v.year > 2100:
            raise bad("far", "is too far away")
        start = info.data.get("open_at")
        if start is not None and v <= start:
            raise bad("window", "must be after open_at")
        if v <= datetime.now(timezone.utc):
            raise bad("past", "must be in the future")
        return v


class CandidateIn(Strict):
    name: Name

    @field_validator("name")
    @classmethod
    def check_name(cls, v):
        return clean_text(v)


class VoteIn(Strict):
    candidate_id: StrictInt = Field(ge=1, le=2147483647)
