from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.domain.survey_enums import QuestionType, SurveyLinkStatus, SurveyLinkType
from app.models.survey import (
    SurveyAnswer,
    SurveyLink,
    SurveyResponse,
    SurveyTemplate,
)
from app.schemas.survey import PublicSurveyRead, PublicSurveySubmit
from app.services.errors import BadRequestError, NotFoundError, ValidationError


def _to_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def _load_link(db: Session, token: str) -> SurveyLink:
    link = db.scalar(
        select(SurveyLink)
        .options(
            joinedload(SurveyLink.template).joinedload(SurveyTemplate.questions),
            joinedload(SurveyLink.customer),
        )
        .where(SurveyLink.token == token)
    )
    if not link:
        raise NotFoundError("Encuesta no encontrada")
    return link


def _validate_link(link: SurveyLink) -> None:
    if link.link_type == SurveyLinkType.UNIQUE and link.status == SurveyLinkStatus.RESPONDED:
        raise BadRequestError("La encuesta ya fue respondida")
    expires_at = _to_utc(link.expires_at)
    if expires_at and expires_at < datetime.now(UTC):
        raise BadRequestError("La encuesta expiro")


def _normalize_answer(question_type: str, value: object) -> dict:
    if question_type in {QuestionType.SCALE, QuestionType.NPS}:
        if not isinstance(value, (int, float)):
            raise ValidationError("Valor numerico invalido")
        return {"number": float(value)}
    if question_type == QuestionType.SINGLE_CHOICE:
        if not isinstance(value, str):
            raise ValidationError("Opcion invalida")
        return {"option": value}
    if question_type == QuestionType.TEXT:
        if not isinstance(value, str):
            raise ValidationError("Texto invalido")
        return {"text": value.strip()}
    raise ValidationError("Tipo de respuesta no soportado")


def get_public_survey(db: Session, token: str) -> PublicSurveyRead:
    link = _load_link(db, token)
    _validate_link(link)
    questions = [
        {
            "id": q.id,
            "prompt": q.prompt,
            "helper_text": q.helper_text,
            "type": q.type,
            "is_required": q.is_required,
            "display_order": q.display_order,
            "options": q.options,
            "min_value": q.min_value,
            "max_value": q.max_value,
        }
        for q in link.template.questions
        if q.is_active
    ]
    return PublicSurveyRead(
        recipient_name=link.customer.full_name if link.customer else None,
        link_type=link.link_type,
        template_name=link.template.name,
        template_description=link.template.description,
        questions=questions,
    )


def submit_response(db: Session, token: str, payload: PublicSurveySubmit) -> dict:
    link = _load_link(db, token)
    _validate_link(link)

    questions = {q.id: q for q in link.template.questions if q.is_active}
    provided = {answer.question_id: answer.value for answer in payload.answers}
    missing = [q.prompt for q in questions.values() if q.is_required and q.id not in provided]
    if missing:
        raise ValidationError(f"Faltan respuestas: {', '.join(missing)}")

    response = SurveyResponse(
        survey_link_id=link.id,
        template_id=link.template_id,
        customer_id=link.customer_id,
        respondent_phone=payload.respondent_phone,
        response_metadata={
            "source": "public_link",
            "link_type": link.link_type,
            "respondent_name": payload.respondent_name,
            "respondent_email": payload.respondent_email,
            "respondent_phone": payload.respondent_phone,
        },
    )
    db.add(response)
    db.flush()

    scale_answers: list[float] = []
    nps_answers: list[float] = []

    for question_id, raw_value in provided.items():
        question = questions.get(question_id)
        if not question:
            continue
        normalized = _normalize_answer(question.type, raw_value)
        if (
            question.type == QuestionType.SINGLE_CHOICE
            and question.options
            and normalized["option"] not in question.options
        ):
            raise ValidationError("Opcion no valida")
        if question.type in {QuestionType.SCALE, QuestionType.NPS}:
            number_value = normalized["number"]
            if question.min_value is not None and number_value < question.min_value:
                raise ValidationError("Valor fuera de rango")
            if question.max_value is not None and number_value > question.max_value:
                raise ValidationError("Valor fuera de rango")
            if question.type == QuestionType.SCALE:
                scale_answers.append(number_value)
            else:
                nps_answers.append(number_value)
        db.add(SurveyAnswer(response_id=response.id, question_id=question.id, value=normalized))

    response.csat_score = (
        round((sum(1 for v in scale_answers if v >= 4) / len(scale_answers)) * 100, 2) if scale_answers else None
    )
    response.nps_score = round(sum(nps_answers) / len(nps_answers), 2) if nps_answers else None
    if link.link_type == SurveyLinkType.UNIQUE:
        link.status = SurveyLinkStatus.RESPONDED

    db.commit()
    return {"status": "ok", "response_id": response.id}
