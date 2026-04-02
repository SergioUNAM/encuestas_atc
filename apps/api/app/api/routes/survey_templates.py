from __future__ import annotations

import re
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.survey import Survey, SurveyQuestion, SurveyTemplate, SurveyTemplateStatus
from app.models.user import User
from app.schemas.survey import SurveyTemplateCreate, SurveyTemplateRead, SurveyTemplateUpdate

router = APIRouter(prefix="/survey-templates", tags=["survey-templates"])


def _slugify(value: str) -> str:
    normalized = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return normalized or "survey"


def _build_survey_code(db: Session, base_name: str) -> str:
    base_code = _slugify(base_name)
    code = base_code
    suffix = 2
    while db.scalar(select(Survey.id).where(Survey.code == code)):
        code = f"{base_code}-{suffix}"
        suffix += 1
    return code


def _template_read(template: SurveyTemplate) -> SurveyTemplateRead:
    return SurveyTemplateRead(
        id=template.id,
        survey_id=template.survey_id,
        name=template.name,
        description=template.description,
        category=template.survey.category if template.survey else None,
        is_active=template.is_active,
        version=template.version,
        status=template.status,
        scoring_config=template.scoring_config,
        published_at=template.published_at,
        created_at=template.created_at,
        updated_at=template.updated_at,
        questions=[question for question in template.questions],
    )


@router.get("", response_model=list[SurveyTemplateRead])
def list_templates(
    survey_id: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[SurveyTemplateRead]:
    stmt = (
        select(SurveyTemplate)
        .options(joinedload(SurveyTemplate.questions), joinedload(SurveyTemplate.survey))
        .order_by(SurveyTemplate.created_at.desc())
    )
    if survey_id:
        stmt = stmt.where(SurveyTemplate.survey_id == survey_id)
    templates = db.scalars(stmt).unique().all()
    return [_template_read(template) for template in templates]


@router.post("", response_model=SurveyTemplateRead, status_code=status.HTTP_201_CREATED)
def create_template(
    payload: SurveyTemplateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
) -> SurveyTemplateRead:
    if payload.survey_id:
        survey = db.get(Survey, payload.survey_id)
        if not survey:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Encuesta no encontrada")
        next_version = (db.scalar(select(func.max(SurveyTemplate.version)).where(SurveyTemplate.survey_id == survey.id)) or 0) + 1
    else:
        survey = Survey(
            code=_build_survey_code(db, payload.name),
            name=payload.name,
            description=payload.description,
            category=payload.category,
            is_active=payload.is_active,
            created_by_id=current_user.id,
        )
        db.add(survey)
        db.flush()
        next_version = 1

    template = SurveyTemplate(
        survey_id=survey.id,
        name=payload.name,
        description=payload.description,
        is_active=payload.is_active,
        version=next_version,
        status=SurveyTemplateStatus.PUBLISHED if payload.is_active else SurveyTemplateStatus.DRAFT,
        scoring_config=payload.scoring_config,
        published_at=datetime.now(UTC) if payload.is_active else None,
        created_by_id=current_user.id,
    )
    template.questions = [SurveyQuestion(**question.model_dump()) for question in payload.questions]
    db.add(template)
    db.commit()
    db.refresh(template)
    db.refresh(template, attribute_names=["questions", "survey"])
    return _template_read(template)


@router.put("/{template_id}", response_model=SurveyTemplateRead)
def update_template(
    template_id: str,
    payload: SurveyTemplateUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
) -> SurveyTemplateRead:
    template = db.scalar(
        select(SurveyTemplate)
        .options(joinedload(SurveyTemplate.questions), joinedload(SurveyTemplate.survey))
        .where(SurveyTemplate.id == template_id)
    )
    if not template:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plantilla no encontrada")

    template.survey.name = payload.name
    template.survey.description = payload.description
    template.survey.category = payload.category
    template.survey.is_active = payload.is_active
    template.name = payload.name
    template.description = payload.description
    template.is_active = payload.is_active
    template.status = SurveyTemplateStatus.PUBLISHED if payload.is_active else SurveyTemplateStatus.DRAFT
    template.published_at = template.published_at or (datetime.now(UTC) if payload.is_active else None)
    template.scoring_config = payload.scoring_config
    template.questions.clear()
    template.questions.extend([SurveyQuestion(**question.model_dump()) for question in payload.questions])
    db.add(template)
    db.commit()
    db.refresh(template)
    db.refresh(template, attribute_names=["questions", "survey"])
    return _template_read(template)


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
