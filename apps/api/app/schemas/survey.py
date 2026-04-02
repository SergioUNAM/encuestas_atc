from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.models.survey import QuestionType


class QuestionBase(BaseModel):
    prompt: str
    helper_text: str | None = None
    type: QuestionType
    is_required: bool = True
    is_active: bool = True
    display_order: int
    options: list[str] | None = None
    min_value: int | None = None
    max_value: int | None = None

    @field_validator("options")
    @classmethod
    def validate_options(cls, value: list[str] | None, info):
        question_type = info.data.get("type")
        if question_type == QuestionType.SINGLE_CHOICE and not value:
            raise ValueError("Las preguntas de opcion unica requieren opciones")
        return value

    @field_validator("max_value")
    @classmethod
    def validate_ranges(cls, value: int | None, info):
        min_value = info.data.get("min_value")
        if value is not None and min_value is not None and value <= min_value:
            raise ValueError("max_value debe ser mayor que min_value")
        return value


class QuestionCreate(QuestionBase):
    pass


class QuestionRead(QuestionBase):
    id: str

    model_config = {"from_attributes": True}


class SurveyTemplateCreate(BaseModel):
    name: str
    description: str | None = None
    is_active: bool = True
    version: int = 1
    scoring_config: dict = Field(default_factory=dict)
    questions: list[QuestionCreate]


class SurveyTemplateUpdate(SurveyTemplateCreate):
    pass


class SurveyTemplateRead(BaseModel):
    id: str
    name: str
    description: str | None
    is_active: bool
    version: int
    scoring_config: dict
    created_at: datetime
    updated_at: datetime
    questions: list[QuestionRead]

    model_config = {"from_attributes": True}


class SurveyLinkCreate(BaseModel):
    customer_id: str
    template_id: str
    interaction_reference: str | None = None
    expires_at: datetime | None = None


class SurveyLinkRead(BaseModel):
    id: str
    token: str
    url: str
    status: str
    interaction_reference: str | None
    expires_at: datetime | None
    created_at: datetime
    customer_id: str
    template_id: str
    created_by_id: str


class AnswerInput(BaseModel):
    question_id: str
    value: str | int | float


class PublicSurveyQuestion(BaseModel):
    id: str
    prompt: str
    helper_text: str | None = None
    type: str
    is_required: bool
    display_order: int
    options: list[str] | None = None
    min_value: int | None = None
    max_value: int | None = None


class PublicSurveyRead(BaseModel):
    customer_name: str
    template_name: str
    template_description: str | None = None
    questions: list[PublicSurveyQuestion]


class PublicSurveySubmit(BaseModel):
    answers: list[AnswerInput]


class SurveyResponseRead(BaseModel):
    id: str
    submitted_at: datetime
    csat_score: float | None
    nps_score: float | None
    customer_name: str
    agent_name: str
    supervisor_name: str | None
    template_name: str
    interaction_reference: str | None
