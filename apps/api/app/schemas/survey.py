from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator

from app.domain.survey_enums import QuestionType, SurveyLinkType, SurveyTemplateStatus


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

    @model_validator(mode="after")
    def validate_question_shape(self):
        if self.type == QuestionType.SINGLE_CHOICE and not self.options:
            raise ValueError("Las preguntas de opcion unica requieren opciones")
        if self.type == QuestionType.TEXT and (self.min_value is not None or self.max_value is not None):
            raise ValueError("Las preguntas de texto no aceptan rangos numericos")
        if self.type in {QuestionType.SCALE, QuestionType.NPS} and (
            self.min_value is None or self.max_value is None
        ):
            raise ValueError("Las preguntas numericas requieren valores minimo y maximo")
        if self.type == QuestionType.NPS and (self.min_value != 0 or self.max_value != 10):
            raise ValueError("La pregunta NPS debe usar rango 0 a 10")
        return self


class QuestionCreate(QuestionBase):
    pass


class QuestionRead(QuestionBase):
    id: str

    model_config = {"from_attributes": True}


class SurveyTemplateCreate(BaseModel):
    survey_id: str | None = None
    name: str
    description: str | None = None
    category: str | None = None
    is_active: bool = True
    version: int = 1
    scoring_config: dict = Field(default_factory=dict)
    questions: list[QuestionCreate]


class SurveyTemplateUpdate(SurveyTemplateCreate):
    pass


class SurveyTemplateRead(BaseModel):
    id: str
    survey_id: str
    name: str
    description: str | None
    category: str | None = None
    is_active: bool
    version: int
    status: SurveyTemplateStatus
    scoring_config: dict
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime
    questions: list[QuestionRead]

    model_config = {"from_attributes": True}


class SurveyRead(BaseModel):
    id: str
    code: str
    name: str
    description: str | None
    category: str | None
    is_active: bool
    latest_template_id: str | None = None
    latest_version: int | None = None
    versions_count: int = 0
    created_at: datetime
    updated_at: datetime


class SurveyLinkCreate(BaseModel):
    customer_id: str | None = None
    template_id: str
    link_type: SurveyLinkType = SurveyLinkType.UNIQUE
    interaction_reference: str | None = None
    expires_at: datetime | None = None

    @model_validator(mode="after")
    def validate_link_target(self):
        if self.link_type == SurveyLinkType.UNIQUE and not self.customer_id:
            raise ValueError("Los links unicos requieren un cliente")
        return self


class SurveyLinkRead(BaseModel):
    id: str
    token: str
    url: str
    link_type: SurveyLinkType
    status: str
    interaction_reference: str | None
    expires_at: datetime | None
    created_at: datetime
    customer_id: str | None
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
    customer_name: str | None = None
    link_type: SurveyLinkType
    template_name: str
    template_description: str | None = None
    questions: list[PublicSurveyQuestion]


class PublicSurveySubmit(BaseModel):
    respondent_name: str | None = None
    respondent_email: EmailStr | None = None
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
