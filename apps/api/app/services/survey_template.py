from __future__ import annotations

import re
from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.domain.survey_enums import SurveyTemplateStatus
from app.models.survey import Survey, SurveyQuestion, SurveyTemplate
from app.models.user import User
from app.schemas.survey import SurveyTemplateCreate, SurveyTemplateRead, SurveyTemplateUpdate
from app.services.authorization import require_roles
from app.services.errors import NotFoundError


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


def _to_read(template: SurveyTemplate) -> SurveyTemplateRead:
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
        questions=list(template.questions),
    )


def list_templates(db: Session, *, survey_id: str | None = None) -> list[SurveyTemplateRead]:
    stmt = (
        select(SurveyTemplate)
        .options(joinedload(SurveyTemplate.questions), joinedload(SurveyTemplate.survey))
        .order_by(SurveyTemplate.created_at.desc())
    )
    if survey_id:
        stmt = stmt.where(SurveyTemplate.survey_id == survey_id)
    return [_to_read(t) for t in db.scalars(stmt).unique().all()]


def create_template(db: Session, payload: SurveyTemplateCreate, current_user: User) -> SurveyTemplateRead:
    require_roles(current_user, "admin")
    if payload.survey_id:
        survey = db.get(Survey, payload.survey_id)
        if not survey:
            raise NotFoundError("Encuesta no encontrada")
        next_version = (
            db.scalar(
                select(func.max(SurveyTemplate.version)).where(SurveyTemplate.survey_id == survey.id)
            )
            or 0
        ) + 1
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
    template.questions = [SurveyQuestion(**q.model_dump()) for q in payload.questions]
    db.add(template)
    db.commit()
    db.refresh(template)
    db.refresh(template, attribute_names=["questions", "survey"])
    return _to_read(template)


def update_template(
    db: Session,
    template_id: str,
    payload: SurveyTemplateUpdate,
    current_user: User,
) -> SurveyTemplateRead:
    require_roles(current_user, "admin")
    template = db.scalar(
        select(SurveyTemplate)
        .options(joinedload(SurveyTemplate.questions), joinedload(SurveyTemplate.survey))
        .where(SurveyTemplate.id == template_id)
    )
    if not template:
        raise NotFoundError("Plantilla no encontrada")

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
    template.questions.extend([SurveyQuestion(**q.model_dump()) for q in payload.questions])
    db.add(template)
    db.commit()
    db.refresh(template)
    db.refresh(template, attribute_names=["questions", "survey"])
    return _to_read(template)


def delete_template(db: Session, template_id: str, current_user: User) -> None:
    require_roles(current_user, "admin")
    template = db.get(SurveyTemplate, template_id)
    if not template:
        raise NotFoundError("Plantilla no encontrada")
    db.delete(template)
    db.commit()
