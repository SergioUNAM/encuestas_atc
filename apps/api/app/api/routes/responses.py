from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.survey import SurveyResponseRead
from app.services.response import list_responses

router = APIRouter(prefix="/responses", tags=["responses"])


@router.get("", response_model=list[SurveyResponseRead])
def get_responses(
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[SurveyResponseRead]:
    return list_responses(db, current_user, search)
