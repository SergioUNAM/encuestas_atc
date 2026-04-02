from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.survey import SurveyLink, SurveyResponse, SurveyTemplate
from app.models.user import User
from app.schemas.survey import SurveyResponseRead

router = APIRouter(prefix="/responses", tags=["responses"])


@router.get("", response_model=list[SurveyResponseRead])
def list_responses(
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[SurveyResponseRead]:
    stmt = (
        select(SurveyResponse)
        .options(
            joinedload(SurveyResponse.customer),
            joinedload(SurveyResponse.survey_link).joinedload(SurveyLink.created_by).joinedload(User.supervisor),
        )
        .join(SurveyLink, SurveyLink.id == SurveyResponse.survey_link_id)
        .join(SurveyTemplate, SurveyTemplate.id == SurveyResponse.template_id)
        .join(User, User.id == SurveyLink.created_by_id)
        .order_by(SurveyResponse.submitted_at.desc())
    )
    if current_user.role.code == "agent":
        stmt = stmt.where(SurveyLink.created_by_id == current_user.id)
    elif current_user.role.code == "supervisor":
        stmt = stmt.where(
            (SurveyLink.created_by_id == current_user.id)
            | (SurveyLink.created_by_id.in_(select(User.id).where(User.supervisor_id == current_user.id)))
        )
    if search:
        stmt = stmt.where(
            or_(
                SurveyLink.interaction_reference.ilike(f"%{search}%"),
                SurveyTemplate.name.ilike(f"%{search}%"),
                User.full_name.ilike(f"%{search}%"),
            )
        )

    rows = db.scalars(stmt).unique().all()
    return [
        SurveyResponseRead(
            id=row.id,
            submitted_at=row.submitted_at,
            csat_score=row.csat_score,
            nps_score=row.nps_score,
            customer_name=(
                row.customer.full_name
                if row.customer
                else row.response_metadata.get("respondent_name") or "Link abierto"
            ),
            agent_name=row.survey_link.created_by.full_name,
            supervisor_name=row.survey_link.created_by.supervisor.full_name if row.survey_link.created_by.supervisor else None,
            template_name=row.survey_link.template.name if row.survey_link.template else "",
            interaction_reference=row.survey_link.interaction_reference,
        )
        for row in rows
    ]
