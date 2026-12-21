from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .services.eligibility import validate_rules

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(pattern=EMAIL_PATTERN, max_length=255)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def _strong_password(cls, value: str) -> str:
        if not any(c.isupper() for c in value):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in value):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in value):
            raise ValueError("Password must contain at least one number")
        return value


class LoginIn(BaseModel):
    email: str = Field(max_length=255)
    password: str = Field(max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    role: str
    is_active: bool
    created_at: datetime


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class MatchIn(BaseModel):
    text: str = Field(default="", max_length=4000)
    overrides: dict[str, Any] = Field(default_factory=dict)  # answers to follow-up questions
    priority: Optional[str] = None


class SchemeIn(BaseModel):
    code: str = Field(min_length=2, max_length=60, pattern=r"^[A-Za-z0-9_\-]+$")
    name: str = Field(min_length=2, max_length=200)
    authority: str = Field(default="", max_length=200)
    description: str = ""
    benefit_summary: str = ""
    source_url: str = Field(default="", max_length=500)
    rules: list[dict[str, Any]] = Field(default_factory=list)
    financial: dict[str, Any] = Field(default_factory=dict)
    documents: list[str] = Field(default_factory=list)
    how_to_apply: dict[str, Any] = Field(default_factory=dict)
    is_active: bool = True

    @field_validator("rules")
    @classmethod
    def _check_rules(cls, v: list[dict[str, Any]]) -> list[dict[str, Any]]:
        try:
            validate_rules(v)
        except ValueError as exc:
            raise ValueError(str(exc)) from exc
        return v


class UserPatch(BaseModel):
    role: Optional[Literal["user", "admin"]] = None
    is_active: Optional[bool] = None
