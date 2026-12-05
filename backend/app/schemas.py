import re

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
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
