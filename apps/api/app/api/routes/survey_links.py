from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.survey import SurveyLinkCreate, SurveyLinkRead, SurveyLinkUpdate
from app.services.survey_link import create_link, list_links, update_link

router = APIRouter(prefix="/survey-links", tags=["survey-links"])


@router.get("", response_model=list[SurveyLinkRead])
def get_links(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[SurveyLinkRead]:
    return list_links(db)


@router.post("", response_model=SurveyLinkRead, status_code=status.HTTP_201_CREATED)
def post_link(
    payload: SurveyLinkCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SurveyLinkRead:
    return create_link(db, payload, current_user)


@router.patch("/{link_id}", response_model=SurveyLinkRead)
def patch_link(
    link_id: str,
    payload: SurveyLinkUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SurveyLinkRead:
    return update_link(db, link_id, payload)
