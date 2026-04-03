from __future__ import annotations

import secrets

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.domain.survey_enums import SurveyLinkType
from app.models.customer import Customer
from app.models.survey import SurveyLink, SurveyTemplate
from app.models.user import User
from app.schemas.survey import SurveyLinkCreate, SurveyLinkRead, SurveyLinkUpdate
from app.services.errors import NotFoundError


def _to_read(link: SurveyLink) -> SurveyLinkRead:
    return SurveyLinkRead(
        id=link.id,
        token=link.token,
        url=f"{settings.frontend_url}/public/surveys/{link.token}",
        link_type=link.link_type,
        status=link.status,
        interaction_reference=link.interaction_reference,
        expires_at=link.expires_at,
        created_at=link.created_at,
        customer_id=link.customer_id,
        template_id=link.template_id,
        created_by_id=link.created_by_id,
    )


def list_links(db: Session) -> list[SurveyLinkRead]:
    stmt = select(SurveyLink).order_by(SurveyLink.created_at.desc())
    return [_to_read(link) for link in db.scalars(stmt).all()]


def create_link(db: Session, payload: SurveyLinkCreate, current_user: User) -> SurveyLinkRead:
    if payload.customer_id and not db.get(Customer, payload.customer_id):
        raise NotFoundError("Cliente no encontrado")
    template = db.get(SurveyTemplate, payload.template_id)
    if not template or not template.is_active:
        raise NotFoundError("Plantilla no disponible")

    customer_id = None if payload.link_type == SurveyLinkType.OPEN else payload.customer_id
    link = SurveyLink(
        token=secrets.token_urlsafe(24),
        customer_id=customer_id,
        template_id=payload.template_id,
        created_by_id=current_user.id,
        link_type=payload.link_type,
        interaction_reference=payload.interaction_reference,
        expires_at=payload.expires_at,
    )
    db.add(link)
    db.commit()
    db.refresh(link)
    return _to_read(link)


def update_link(db: Session, link_id: str, payload: SurveyLinkUpdate) -> SurveyLinkRead:
    link = db.get(SurveyLink, link_id)
    if not link:
        raise NotFoundError("Enlace no encontrado")

    link.interaction_reference = payload.interaction_reference
    link.expires_at = payload.expires_at

    db.add(link)
    db.commit()
    db.refresh(link)
    return _to_read(link)
