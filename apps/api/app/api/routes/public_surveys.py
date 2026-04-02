from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.db.session import get_db
from app.models.survey import QuestionType, SurveyAnswer, SurveyLink, SurveyLinkStatus, SurveyLinkType, SurveyResponse, SurveyTemplate
from app.schemas.survey import PublicSurveyRead, PublicSurveySubmit

router = APIRouter(prefix="/public/surveys", tags=["public-surveys"])


def _validate_link(link: SurveyLink) -> None:
    if link.link_type == SurveyLinkType.UNIQUE and link.status == SurveyLinkStatus.RESPONDED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="La encuesta ya fue respondida")
    if link.expires_at and link.expires_at < datetime.now(UTC):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="La encuesta expiro")


@router.get("/{token}", response_model=PublicSurveyRead)
def get_public_survey(token: str, db: Session = Depends(get_db)) -> PublicSurveyRead:
    link = db.scalar(
        select(SurveyLink)
        .options(joinedload(SurveyLink.template).joinedload(SurveyTemplate.questions), joinedload(SurveyLink.customer))
        .where(SurveyLink.token == token)
    )
    if not link:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Encuesta no encontrada")
    _validate_link(link)
    questions = [
        {
            "id": question.id,
            "prompt": question.prompt,
            "helper_text": question.helper_text,
            "type": question.type,
            "is_required": question.is_required,
            "display_order": question.display_order,
            "options": question.options,
            "min_value": question.min_value,
            "max_value": question.max_value,
        }
        for question in link.template.questions
        if question.is_active
    ]
    return PublicSurveyRead(
        customer_name=link.customer.full_name if link.customer else None,
        link_type=link.link_type,
        template_name=link.template.name,
        template_description=link.template.description,
        questions=questions,
    )


def _normalize_answer(question_type: str, value):
    if question_type in {QuestionType.SCALE, QuestionType.NPS}:
        if not isinstance(value, (int, float)):
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Valor numerico invalido")
        return {"number": float(value)}
    if question_type == QuestionType.SINGLE_CHOICE:
        if not isinstance(value, str):
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Opcion invalida")
        return {"option": value}
    if question_type == QuestionType.TEXT:
        if not isinstance(value, str):
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Texto invalido")
        return {"text": value.strip()}
    raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Tipo de respuesta no soportado")


@router.post("/{token}/responses", status_code=status.HTTP_201_CREATED)
def submit_public_survey(token: str, payload: PublicSurveySubmit, db: Session = Depends(get_db)) -> dict:
    link = db.scalar(
        select(SurveyLink)
        .options(joinedload(SurveyLink.template).joinedload(SurveyTemplate.questions), joinedload(SurveyLink.customer))
        .where(SurveyLink.token == token)
    )
    if not link:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Encuesta no encontrada")
    _validate_link(link)

    questions = {question.id: question for question in link.template.questions if question.is_active}
    provided = {answer.question_id: answer.value for answer in payload.answers}
    missing = [question.prompt for question in questions.values() if question.is_required and question.id not in provided]
    if missing:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Faltan respuestas: {', '.join(missing)}")

    response = SurveyResponse(
        survey_link_id=link.id,
        template_id=link.template_id,
        customer_id=link.customer_id,
        response_metadata={
            "source": "public_link",
            "link_type": link.link_type,
            "respondent_name": payload.respondent_name,
            "respondent_email": payload.respondent_email,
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
        if question.type == QuestionType.SINGLE_CHOICE and question.options and normalized["option"] not in question.options:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Opcion no valida")
        if question.type in {QuestionType.SCALE, QuestionType.NPS}:
            number_value = normalized["number"]
            if question.min_value is not None and number_value < question.min_value:
                raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Valor fuera de rango")
            if question.max_value is not None and number_value > question.max_value:
                raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Valor fuera de rango")
            if question.type == QuestionType.SCALE:
                scale_answers.append(number_value)
            else:
                nps_answers.append(number_value)
        db.add(SurveyAnswer(response_id=response.id, question_id=question.id, value=normalized))

    response.csat_score = round((sum(1 for value in scale_answers if value >= 4) / len(scale_answers)) * 100, 2) if scale_answers else None
    response.nps_score = round(sum(nps_answers) / len(nps_answers), 2) if nps_answers else None
    if link.link_type == SurveyLinkType.UNIQUE:
        link.status = SurveyLinkStatus.RESPONDED

    db.commit()
    return {"status": "ok", "response_id": response.id}
