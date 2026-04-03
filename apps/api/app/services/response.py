from __future__ import annotations

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.customer import Customer
from app.models.survey import SurveyLink, SurveyResponse, SurveyTemplate
from app.schemas.survey import SurveyResponseRead


def list_responses(
    db: Session,
    search: str | None = None,
) -> list[SurveyResponseRead]:
    stmt = (
        select(SurveyResponse)
        .options(
            joinedload(SurveyResponse.customer),
            joinedload(SurveyResponse.survey_link).joinedload(SurveyLink.template),
        )
        .join(SurveyLink, SurveyLink.id == SurveyResponse.survey_link_id)
        .join(SurveyTemplate, SurveyTemplate.id == SurveyResponse.template_id)
        .outerjoin(Customer, Customer.id == SurveyResponse.customer_id)
        .order_by(SurveyResponse.submitted_at.desc())
    )

    if search:
        stmt = stmt.where(
            or_(
                SurveyLink.interaction_reference.ilike(f"%{search}%"),
                SurveyTemplate.name.ilike(f"%{search}%"),
                Customer.full_name.ilike(f"%{search}%"),
                SurveyResponse.respondent_phone.ilike(f"%{search}%"),
                SurveyResponse.response_metadata["respondent_name"].as_string().ilike(f"%{search}%"),
            )
        )

    rows = db.scalars(stmt).unique().all()
    return [
        SurveyResponseRead(
            id=row.id,
            submitted_at=row.submitted_at,
            csat_score=row.csat_score,
            nps_score=row.nps_score,
            respondent_name=(
                row.customer.full_name
                if row.customer
                else row.response_metadata.get("respondent_name") or "Respuesta publica"
            ),
            respondent_phone=row.respondent_phone,
            link_type=row.survey_link.link_type,
            template_name=row.survey_link.template.name if row.survey_link.template else "",
            interaction_reference=row.survey_link.interaction_reference,
        )
        for row in rows
    ]
