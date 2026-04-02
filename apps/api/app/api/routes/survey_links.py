from __future__ import annotations

import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.db.session import get_db
from app.models.customer import Customer
from app.models.survey import SurveyLink, SurveyLinkType, SurveyTemplate
from app.models.user import User
from app.schemas.survey import SurveyLinkCreate, SurveyLinkRead

router = APIRouter(prefix="/survey-links", tags=["survey-links"])


def _link_read(link: SurveyLink) -> SurveyLinkRead:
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


@router.get("", response_model=list[SurveyLinkRead])
def list_links(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[SurveyLinkRead]:
    stmt = select(SurveyLink).order_by(SurveyLink.created_at.desc())
    if current_user.role.code == "agent":
        stmt = stmt.where(SurveyLink.created_by_id == current_user.id)
    elif current_user.role.code == "supervisor":
        stmt = stmt.where(
            (SurveyLink.created_by_id == current_user.id)
            | (SurveyLink.created_by_id.in_(select(User.id).where(User.supervisor_id == current_user.id)))
        )
    links = db.scalars(stmt).all()
    return [_link_read(link) for link in links]


@router.post("", response_model=SurveyLinkRead, status_code=status.HTTP_201_CREATED)
def create_link(
    payload: SurveyLinkCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SurveyLinkRead:
    if payload.customer_id and not db.get(Customer, payload.customer_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado")
    template = db.get(SurveyTemplate, payload.template_id)
    if not template or not template.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plantilla no disponible")
    if payload.link_type == SurveyLinkType.OPEN:
        customer_id = None
    else:
        customer_id = payload.customer_id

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
    return _link_read(link)
