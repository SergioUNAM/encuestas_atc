from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.schemas.dashboard import DashboardPayload
from app.services.dashboard import get_dashboard_metrics

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardPayload)
def dashboard(
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    survey_id: str | None = Query(default=None),
    template_id: str | None = Query(default=None),
    agent_id: str | None = Query(default=None),
    supervisor_id: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> DashboardPayload:
    return get_dashboard_metrics(db, current_user, start_date, end_date, survey_id, template_id, agent_id, supervisor_id)
