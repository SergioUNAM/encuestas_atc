from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.survey import Survey
from app.models.user import User
from app.schemas.survey import SurveyRead

router = APIRouter(prefix="/surveys", tags=["surveys"])


@router.get("", response_model=list[SurveyRead])
def list_surveys(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[SurveyRead]:
    surveys = (
        db.scalars(select(Survey).options(joinedload(Survey.templates)).order_by(Survey.created_at.desc()))
        .unique()
        .all()
    )

    return [
        SurveyRead(
            id=survey.id,
            code=survey.code,
            name=survey.name,
            description=survey.description,
            category=survey.category,
            is_active=survey.is_active,
            latest_template_id=survey.templates[0].id if survey.templates else None,
            latest_version=survey.templates[0].version if survey.templates else None,
            versions_count=len(survey.templates),
            created_at=survey.created_at,
            updated_at=survey.updated_at,
        )
        for survey in surveys
    ]
