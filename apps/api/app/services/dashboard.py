from __future__ import annotations

from datetime import datetime

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session, joinedload

from app.domain.survey_enums import QuestionType, SurveyLinkStatus, SurveyLinkType
from app.models.survey import SurveyLink, SurveyResponse, SurveyTemplate
from app.schemas.dashboard import (
    DashboardBreakdownItem,
    DashboardPayload,
    DashboardSummary,
    QuestionAnalytics,
    QuestionBreakdownItem,
)

_STATUS_LABELS = {
    SurveyLinkStatus.PENDING: "Pendiente",
    SurveyLinkStatus.RESPONDED: "Respondido",
    SurveyLinkStatus.EXPIRED: "Expirado",
}

_LINK_TYPE_LABELS = {
    SurveyLinkType.UNIQUE: "Unico",
    SurveyLinkType.OPEN: "Reutilizable",
}


def _build_link_filters(start_date: datetime | None, end_date: datetime | None) -> list:
    filters = []
    if start_date:
        filters.append(SurveyLink.created_at >= start_date)
    if end_date:
        filters.append(SurveyLink.created_at <= end_date)
    return filters


def _build_breakdown(rows, label_map: dict[str, str]) -> list[DashboardBreakdownItem]:
    total = sum(int(row.count or 0) for row in rows)
    return [
        DashboardBreakdownItem(
            label=label_map.get(row.key, row.key),
            count=int(row.count or 0),
            percentage=round(((row.count or 0) / total) * 100, 2) if total else 0.0,
        )
        for row in rows
    ]


def _build_link_breakdowns(
    db: Session,
    *,
    link_filters: list,
) -> tuple[list[DashboardBreakdownItem], list[DashboardBreakdownItem]]:
    status_rows = db.execute(
        select(
            SurveyLink.status.label("key"),
            func.count(SurveyLink.id).label("count"),
        )
        .where(*link_filters)
        .group_by(SurveyLink.status)
        .order_by(SurveyLink.status.asc())
    ).all()
    type_rows = db.execute(
        select(
            SurveyLink.link_type.label("key"),
            func.count(SurveyLink.id).label("count"),
        )
        .where(*link_filters)
        .group_by(SurveyLink.link_type)
        .order_by(SurveyLink.link_type.asc())
    ).all()
    return (
        _build_breakdown(status_rows, _STATUS_LABELS),
        _build_breakdown(type_rows, _LINK_TYPE_LABELS),
    )


def _build_question_analytics(
    db: Session,
    *,
    link_filters: list,
    survey_id: str | None,
    template_id: str | None,
) -> list[QuestionAnalytics]:
    if not template_id and survey_id:
        template_id = db.scalar(
            select(SurveyTemplate.id)
            .where(SurveyTemplate.survey_id == survey_id)
            .order_by(SurveyTemplate.version.desc())
            .limit(1)
        )
    if not template_id:
        return []

    template = db.scalar(
        select(SurveyTemplate)
        .options(joinedload(SurveyTemplate.questions))
        .where(SurveyTemplate.id == template_id)
    )
    if not template:
        return []

    responses = (
        db.scalars(
            select(SurveyResponse)
            .options(joinedload(SurveyResponse.answers))
            .join(SurveyLink, SurveyLink.id == SurveyResponse.survey_link_id)
            .where(*link_filters)
            .order_by(SurveyResponse.submitted_at.desc())
        )
        .unique()
        .all()
    )

    answers_by_question: dict[str, list[tuple[SurveyResponse, dict]]] = {
        question.id: [] for question in template.questions if question.is_active
    }
    for response in responses:
        for answer in response.answers:
            if answer.question_id in answers_by_question:
                answers_by_question[answer.question_id].append((response, answer.value or {}))

    analytics: list[QuestionAnalytics] = []
    for question in template.questions:
        if not question.is_active:
            continue

        answers = answers_by_question.get(question.id, [])
        responses_count = len(answers)
        breakdown: list[QuestionBreakdownItem] = []
        comments: list[str] = []
        average_score: float | None = None

        if question.type in {QuestionType.SCALE, QuestionType.NPS}:
            numeric_values = [
                float(answer_value.get("number"))
                for _, answer_value in answers
                if answer_value.get("number") is not None
            ]
            if numeric_values:
                average_score = round(sum(numeric_values) / len(numeric_values), 2)

            if question.min_value is not None and question.max_value is not None:
                counts = {value: 0 for value in range(question.min_value, question.max_value + 1)}
                for value in numeric_values:
                    int_value = int(value)
                    if int_value in counts:
                        counts[int_value] += 1
                breakdown = [
                    QuestionBreakdownItem(
                        label=str(value),
                        count=count,
                        percentage=round((count / responses_count) * 100, 2) if responses_count else 0.0,
                    )
                    for value, count in counts.items()
                ]

        elif question.type == QuestionType.SINGLE_CHOICE:
            option_counts = {option: 0 for option in (question.options or [])}
            for _, answer_value in answers:
                option = answer_value.get("option")
                if option in option_counts:
                    option_counts[option] += 1
            breakdown = [
                QuestionBreakdownItem(
                    label=option,
                    count=count,
                    percentage=round((count / responses_count) * 100, 2) if responses_count else 0.0,
                )
                for option, count in option_counts.items()
            ]

        elif question.type == QuestionType.TEXT:
            comments = [
                text
                for _, answer_value in answers
                if (text := (answer_value.get("text") or "").strip())
            ][:5]

        analytics.append(
            QuestionAnalytics(
                question_id=question.id,
                prompt=question.prompt,
                type=question.type,
                responses_count=responses_count,
                average_score=average_score,
                min_value=question.min_value,
                max_value=question.max_value,
                breakdown=breakdown,
                comments=comments,
            )
        )

    return analytics


def get_dashboard_metrics(
    db: Session,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    survey_id: str | None = None,
    template_id: str | None = None,
) -> DashboardPayload:
    link_filters = _build_link_filters(start_date, end_date)

    if survey_id:
        link_filters.append(
            SurveyLink.template_id.in_(
                select(SurveyTemplate.id).where(SurveyTemplate.survey_id == survey_id)
            )
        )
    if template_id:
        link_filters.append(SurveyLink.template_id == template_id)

    total_links = db.scalar(select(func.count(SurveyLink.id)).where(*link_filters)) or 0

    response_row = db.execute(
        select(
            func.count(SurveyResponse.id).label("responses"),
            func.count(func.distinct(SurveyResponse.survey_link_id)).label("responded_links"),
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
    ).one()
    total_responses = int(response_row.responses or 0)
    responded_links = int(response_row.responded_links or 0)
    average_csat = float(response_row.avg_csat or 0)
    nps = float(response_row.nps or 0)
    response_rate = round((responded_links / total_links) * 100, 2) if total_links else 0.0

    links_by_status, links_by_type = _build_link_breakdowns(db, link_filters=link_filters)
    questions = _build_question_analytics(
        db,
        link_filters=link_filters,
        survey_id=survey_id,
        template_id=template_id,
    )

    return DashboardPayload(
        summary=DashboardSummary(
            total_links=int(total_links),
            total_responses=total_responses,
            response_rate=response_rate,
            average_csat=round(average_csat, 2),
            nps=round(nps, 2),
        ),
        links_by_status=links_by_status,
        links_by_type=links_by_type,
        questions=questions,
    )
