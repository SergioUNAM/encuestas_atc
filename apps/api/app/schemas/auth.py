from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CurrentUser(BaseModel):
    id: str
    full_name: str
    email: EmailStr
    role: str
    supervisor_id: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
