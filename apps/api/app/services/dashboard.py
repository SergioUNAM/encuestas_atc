from __future__ import annotations

from datetime import datetime

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.survey import SurveyLink, SurveyResponse
from app.models.user import User
from app.schemas.dashboard import AgentPerformance, DashboardPayload, DashboardSummary


def _build_link_filters(start_date: datetime | None, end_date: datetime | None):
    filters = []
    if start_date:
        filters.append(SurveyLink.created_at >= start_date)
    if end_date:
        filters.append(SurveyLink.created_at <= end_date)
    return filters


def get_dashboard_metrics(
    db: Session,
    current_user: User,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    agent_id: str | None = None,
    supervisor_id: str | None = None,
) -> DashboardPayload:
    link_filters = _build_link_filters(start_date, end_date)

    if current_user.role.code == "agent":
        link_filters.append(SurveyLink.created_by_id == current_user.id)
    elif current_user.role.code == "supervisor":
        link_filters.append(
            SurveyLink.created_by_id.in_(
                select(User.id).where((User.supervisor_id == current_user.id) | (User.id == current_user.id))
            )
        )

    if agent_id:
        link_filters.append(SurveyLink.created_by_id == agent_id)
    if supervisor_id:
        link_filters.append(SurveyLink.created_by_id.in_(select(User.id).where(User.supervisor_id == supervisor_id)))

    total_links = db.scalar(select(func.count(SurveyLink.id)).where(*link_filters)) or 0

    response_scope = (
        select(
            func.count(SurveyResponse.id).label("responses"),
            func.coalesce(func.avg(SurveyResponse.csat_score), 0).label("avg_csat"),
            func.coalesce(
                (
                    (
                        func.sum(case((SurveyResponse.nps_score >= 9, 1), else_=0))
                        - func.sum(case((SurveyResponse.nps_score <= 6, 1), else_=0))
                    )
                    * 100.0
                    / func.nullif(func.count(SurveyResponse.id), 0)
                ),
                0,
            ).label("nps"),
        )
        .join(SurveyLink, SurveyLink.id == SurveyResponse.survey_link_id)
        .where(*link_filters)
    )
    response_row = db.execute(response_scope).one()
    total_responses = int(response_row.responses or 0)
    average_csat = float(response_row.avg_csat or 0)
    nps = float(response_row.nps or 0)
    response_rate = round((total_responses / total_links) * 100, 2) if total_links else 0.0

    supervisor_alias = User.__table__.alias("supervisors")
    agent_rows = db.execute(
        select(
            User.id,
            User.full_name,
            User.supervisor_id,
            supervisor_alias.c.full_name.label("supervisor_name"),
            func.count(func.distinct(SurveyLink.id)).label("links_sent"),
            func.count(func.distinct(SurveyResponse.id)).label("responses_count"),
            func.coalesce(func.avg(SurveyResponse.csat_score), 0).label("average_csat"),
            func.coalesce(
                (
                    (
                        func.sum(case((SurveyResponse.nps_score >= 9, 1), else_=0))
                        - func.sum(case((SurveyResponse.nps_score <= 6, 1), else_=0))
                    )
                    * 100.0
                    / func.nullif(func.count(SurveyResponse.id), 0)
                ),
                0,
            ).label("nps"),
        )
        .join(SurveyLink, SurveyLink.created_by_id == User.id)
        .outerjoin(SurveyResponse, SurveyResponse.survey_link_id == SurveyLink.id)
        .outerjoin(supervisor_alias, supervisor_alias.c.id == User.supervisor_id)
        .where(*link_filters)
        .group_by(User.id, User.full_name, User.supervisor_id, supervisor_alias.c.full_name)
        .order_by(User.full_name.asc())
    ).all()

    agents = [
        AgentPerformance(
            agent_id=row.id,
            agent_name=row.full_name,
            supervisor_id=row.supervisor_id,
            supervisor_name=row.supervisor_name,
            links_sent=int(row.links_sent or 0),
            responses_count=int(row.responses_count or 0),
            response_rate=round(((row.responses_count or 0) / row.links_sent) * 100, 2) if row.links_sent else 0.0,
            average_csat=float(row.average_csat or 0),
            nps=float(row.nps or 0),
        )
        for row in agent_rows
    ]

    return DashboardPayload(
        summary=DashboardSummary(
            total_links=int(total_links),
            total_responses=total_responses,
            response_rate=response_rate,
            average_csat=round(average_csat, 2),
            nps=round(nps, 2),
        ),
        agents=agents,
    )
