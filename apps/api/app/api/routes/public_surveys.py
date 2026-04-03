from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.survey import PublicSurveyRead, PublicSurveySubmit
from app.services.public_survey import get_public_survey, submit_response

router = APIRouter(prefix="/public/surveys", tags=["public-surveys"])


@router.get("/{token}", response_model=PublicSurveyRead)
def get_public_survey_endpoint(token: str, db: Session = Depends(get_db)) -> PublicSurveyRead:
    return get_public_survey(db, token)


@router.post("/{token}/responses", status_code=status.HTTP_201_CREATED)
def submit_public_survey_endpoint(
    token: str, payload: PublicSurveySubmit, db: Session = Depends(get_db)
) -> dict:
    return submit_response(db, token, payload)
