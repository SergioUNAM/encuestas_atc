from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.survey import SurveyTemplateCreate, SurveyTemplateRead, SurveyTemplateUpdate
from app.services.survey_template import (
    create_template,
    delete_template,
    list_templates,
    update_template,
)

router = APIRouter(prefix="/survey-templates", tags=["survey-templates"])


@router.get("", response_model=list[SurveyTemplateRead])
def get_templates(
    survey_id: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[SurveyTemplateRead]:
    return list_templates(db, survey_id=survey_id)


@router.post("", response_model=SurveyTemplateRead, status_code=status.HTTP_201_CREATED)
def post_template(
    payload: SurveyTemplateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SurveyTemplateRead:
    return create_template(db, payload, current_user)


@router.put("/{template_id}", response_model=SurveyTemplateRead)
def put_template(
    template_id: str,
    payload: SurveyTemplateUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SurveyTemplateRead:
    return update_template(db, template_id, payload, current_user)


@router.delete(
    "/{template_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_model=None,
    response_class=Response,
)
def delete_template_endpoint(
    template_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    delete_template(db, template_id, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
