from __future__ import annotations

from app.models.user import User
from app.services.errors import ForbiddenError


def require_roles(current_user: User, *allowed: str) -> None:
    if current_user.role.code not in allowed:
        raise ForbiddenError("Sin permisos")
