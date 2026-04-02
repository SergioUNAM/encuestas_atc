from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.survey import SurveyQuestion, SurveyTemplate
from app.models.user import User
from app.schemas.survey import SurveyTemplateCreate, SurveyTemplateRead, SurveyTemplateUpdate

router = APIRouter(prefix="/survey-templates", tags=["survey-templates"])


@router.get("", response_model=list[SurveyTemplateRead])
def list_templates(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[SurveyTemplateRead]:
    templates = db.scalars(
        select(SurveyTemplate).options(joinedload(SurveyTemplate.questions)).order_by(SurveyTemplate.created_at.desc())
    ).unique().all()
    return [SurveyTemplateRead.model_validate(template) for template in templates]


@router.post("", response_model=SurveyTemplateRead, status_code=status.HTTP_201_CREATED)
def create_template(
    payload: SurveyTemplateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
) -> SurveyTemplateRead:
    template = SurveyTemplate(
        name=payload.name,
        description=payload.description,
        is_active=payload.is_active,
        version=payload.version,
        scoring_config=payload.scoring_config,
        created_by_id=current_user.id,
    )
    template.questions = [SurveyQuestion(**question.model_dump()) for question in payload.questions]
    db.add(template)
    db.commit()
    db.refresh(template)
    db.refresh(template, attribute_names=["questions"])
    return SurveyTemplateRead.model_validate(template)


@router.put("/{template_id}", response_model=SurveyTemplateRead)
def update_template(
    template_id: str,
    payload: SurveyTemplateUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
) -> SurveyTemplateRead:
    template = db.scalar(
        select(SurveyTemplate).options(joinedload(SurveyTemplate.questions)).where(SurveyTemplate.id == template_id)
    )
    if not template:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plantilla no encontrada")

    template.name = payload.name
    template.description = payload.description
    template.is_active = payload.is_active
    template.version = payload.version
    template.scoring_config = payload.scoring_config
    template.questions.clear()
    template.questions.extend([SurveyQuestion(**question.model_dump()) for question in payload.questions])
    db.add(template)
    db.commit()
    db.refresh(template)
    db.refresh(template, attribute_names=["questions"])
    return SurveyTemplateRead.model_validate(template)


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_template(
    template_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    template = db.get(SurveyTemplate, template_id)
    if not template:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plantilla no encontrada")
    db.delete(template)
    db.commit()
