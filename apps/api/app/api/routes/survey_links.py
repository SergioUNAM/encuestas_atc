from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.survey import SurveyLinkCreate, SurveyLinkRead
from app.services.survey_link import create_link, list_links

router = APIRouter(prefix="/survey-links", tags=["survey-links"])


@router.get("", response_model=list[SurveyLinkRead])
def get_links(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[SurveyLinkRead]:
    return list_links(db, current_user)


@router.post("", response_model=SurveyLinkRead, status_code=status.HTTP_201_CREATED)
def post_link(
    payload: SurveyLinkCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SurveyLinkRead:
    return create_link(db, payload, current_user)
