from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.survey import SurveyRead
from app.services.survey import list_surveys

router = APIRouter(prefix="/surveys", tags=["surveys"])


@router.get("", response_model=list[SurveyRead])
def get_surveys(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[SurveyRead]:
    return list_surveys(db)
