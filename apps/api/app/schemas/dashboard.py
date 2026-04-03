from __future__ import annotations

from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_links: int
    total_responses: int
    response_rate: float
    average_csat: float
    nps: float


class DashboardBreakdownItem(BaseModel):
    label: str
    count: int
    percentage: float


class QuestionBreakdownItem(BaseModel):
    label: str
    count: int
    percentage: float


class QuestionAnalytics(BaseModel):
    question_id: str
    prompt: str
    type: str
    responses_count: int
    average_score: float | None = None
    min_value: int | None = None
    max_value: int | None = None
    breakdown: list[QuestionBreakdownItem]
    comments: list[str]


class DashboardPayload(BaseModel):
    summary: DashboardSummary
    links_by_status: list[DashboardBreakdownItem]
    links_by_type: list[DashboardBreakdownItem]
    questions: list[QuestionAnalytics]
