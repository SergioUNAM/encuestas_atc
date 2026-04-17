from __future__ import annotations

from enum import StrEnum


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
