from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr


class CustomerCreate(BaseModel):
    full_name: str
    email: EmailStr | None = None
    phone: str | None = None
    external_ref: str | None = None


class CustomerRead(CustomerCreate):
    id: str
    created_at: datetime

    model_config = {"from_attributes": True}
