from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class QuestionType(StrEnum):
    SCALE = "scale"
    SINGLE_CHOICE = "single_choice"
    TEXT = "text"
    NPS = "nps"


class SurveyLinkStatus(StrEnum):
    PENDING = "pending"
    RESPONDED = "responded"
    EXPIRED = "expired"


class SurveyLinkType(StrEnum):
    UNIQUE = "unique"
    OPEN = "open"


class SurveyTemplateStatus(StrEnum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class Survey(Base):
    __tablename__ = "surveys"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    code: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text(), nullable=True)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_by_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    created_by = relationship("User", back_populates="surveys")
    templates = relationship(
        "SurveyTemplate",
        back_populates="survey",
        order_by="desc(SurveyTemplate.version)",
        cascade="all, delete-orphan",
    )


class SurveyTemplate(Base):
    __tablename__ = "survey_templates"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    survey_id: Mapped[str] = mapped_column(ForeignKey("surveys.id"), index=True)
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text(), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    version: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String(30), default=SurveyTemplateStatus.PUBLISHED)
    scoring_config: Mapped[dict] = mapped_column(JSON, default=dict)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    survey = relationship("Survey", back_populates="templates")
    created_by = relationship("User", back_populates="survey_templates")
    questions = relationship(
        "SurveyQuestion",
        back_populates="template",
        cascade="all, delete-orphan",
        order_by="SurveyQuestion.display_order",
    )
    links = relationship("SurveyLink", back_populates="template")


class SurveyQuestion(Base):
    __tablename__ = "survey_questions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    template_id: Mapped[str] = mapped_column(ForeignKey("survey_templates.id", ondelete="CASCADE"))
    prompt: Mapped[str] = mapped_column(Text())
    helper_text: Mapped[str | None] = mapped_column(Text(), nullable=True)
    type: Mapped[str] = mapped_column(String(50))
    is_required: Mapped[bool] = mapped_column(Boolean, default=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    display_order: Mapped[int] = mapped_column(Integer)
    options: Mapped[list | None] = mapped_column(JSON, nullable=True)
    min_value: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_value: Mapped[int | None] = mapped_column(Integer, nullable=True)

    template = relationship("SurveyTemplate", back_populates="questions")
    answers = relationship("SurveyAnswer", back_populates="question")


class SurveyLink(Base):
    __tablename__ = "survey_links"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    token: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    status: Mapped[str] = mapped_column(String(30), default=SurveyLinkStatus.PENDING)
    link_type: Mapped[str] = mapped_column(String(30), default=SurveyLinkType.UNIQUE)
    interaction_reference: Mapped[str | None] = mapped_column(String(100), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    customer_id: Mapped[str | None] = mapped_column(ForeignKey("customers.id"), nullable=True)
    template_id: Mapped[str] = mapped_column(ForeignKey("survey_templates.id"))
    created_by_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    customer = relationship("Customer", back_populates="survey_links")
    template = relationship("SurveyTemplate", back_populates="links")
    created_by = relationship("User", back_populates="survey_links")
    responses = relationship("SurveyResponse", back_populates="survey_link")


class SurveyResponse(Base):
    __tablename__ = "survey_responses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    survey_link_id: Mapped[str] = mapped_column(ForeignKey("survey_links.id"), index=True)
    template_id: Mapped[str] = mapped_column(ForeignKey("survey_templates.id"), index=True)
    customer_id: Mapped[str | None] = mapped_column(ForeignKey("customers.id"), index=True, nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    csat_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    nps_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    response_metadata: Mapped[dict] = mapped_column(JSON, default=dict)

    survey_link = relationship("SurveyLink", back_populates="responses")
    customer = relationship("Customer", back_populates="survey_responses")
    answers = relationship("SurveyAnswer", back_populates="response", cascade="all, delete-orphan")


class SurveyAnswer(Base):
    __tablename__ = "survey_answers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    response_id: Mapped[str] = mapped_column(ForeignKey("survey_responses.id", ondelete="CASCADE"), index=True)
    question_id: Mapped[str] = mapped_column(ForeignKey("survey_questions.id"), index=True)
    value: Mapped[dict] = mapped_column(JSON, default=dict)

    response = relationship("SurveyResponse", back_populates="answers")
    question = relationship("SurveyQuestion", back_populates="answers")
