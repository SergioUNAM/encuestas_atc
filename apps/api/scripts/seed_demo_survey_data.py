from __future__ import annotations

import argparse
import random
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select

from app.core.config import settings
from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.survey import (
    QuestionType,
    Survey,
    SurveyAnswer,
    SurveyLink,
    SurveyLinkType,
    SurveyQuestion,
    SurveyResponse,
    SurveyTemplate,
)
from app.models.user import Role, User

DEMO_TEMPLATE_NAME = "Encuesta demo de experiencia de servicio"
DEMO_SOURCE = "simulated_public_seed"


@dataclass
class DemoUsers:
    admin: User
    creators: list[User]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Carga una base simulada de respuestas para probar analytics."
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--links-per-creator", type=int, default=2)
    parser.add_argument("--responses-per-link", type=int, default=12)
    return parser.parse_args()


def _get_or_create_role(db, code: str, name: str) -> Role:
    role = db.scalar(select(Role).where(Role.code == code))
    if role:
        return role
    role = Role(code=code, name=name)
    db.add(role)
    db.flush()
    return role


def _get_or_create_user(
    db,
    *,
    email: str,
    full_name: str,
    password: str,
    role_id: str,
) -> User:
    user = db.scalar(select(User).where(User.email == email))
    if user:
        if user.role_id != role_id:
            user.role_id = role_id
        return user

    user = User(
        email=email,
        full_name=full_name,
        password_hash=get_password_hash(password),
        role_id=role_id,
    )
    db.add(user)
    db.flush()
    return user


def _ensure_demo_users(db) -> DemoUsers:
    admin_role = _get_or_create_role(db, "admin", "Administrador")
    creator_role = _get_or_create_role(db, "creator", "Creador")

    admin = _get_or_create_user(
        db,
        email="admin.demo.analytics@surveybuilder.example.com",
        full_name="Admin Demo Analytics",
        password="Admin123!",
        role_id=admin_role.id,
    )
    creators = [
        _get_or_create_user(
            db,
            email="creador.norte.demo@surveybuilder.example.com",
            full_name="Creador Norte",
            password="Creator123!",
            role_id=creator_role.id,
        ),
        _get_or_create_user(
            db,
            email="creador.centro.demo@surveybuilder.example.com",
            full_name="Creador Centro",
            password="Creator123!",
            role_id=creator_role.id,
        ),
        _get_or_create_user(
            db,
            email="creador.sur.demo@surveybuilder.example.com",
            full_name="Creador Sur",
            password="Creator123!",
            role_id=creator_role.id,
        ),
    ]
    db.flush()
    return DemoUsers(admin=admin, creators=creators)


def _reset_demo_dataset(db) -> None:
    demo_template = db.scalar(
        select(SurveyTemplate).where(SurveyTemplate.name == DEMO_TEMPLATE_NAME)
    )
    if not demo_template:
        return
    demo_survey = db.get(Survey, demo_template.survey_id)

    demo_link_ids = db.scalars(
        select(SurveyLink.id).where(SurveyLink.template_id == demo_template.id)
    ).all()
    demo_response_ids = db.scalars(
        select(SurveyResponse.id).where(SurveyResponse.template_id == demo_template.id)
    ).all()

    if demo_response_ids:
        db.execute(delete(SurveyAnswer).where(SurveyAnswer.response_id.in_(demo_response_ids)))
        db.execute(delete(SurveyResponse).where(SurveyResponse.id.in_(demo_response_ids)))
    if demo_link_ids:
        db.execute(delete(SurveyLink).where(SurveyLink.id.in_(demo_link_ids)))

    db.execute(delete(SurveyQuestion).where(SurveyQuestion.template_id == demo_template.id))
    db.delete(demo_template)
    if demo_survey:
        db.delete(demo_survey)
    db.flush()


def _create_demo_template(db, admin_id: str) -> SurveyTemplate:
    survey = Survey(
        code="service-experience-demo",
        name=DEMO_TEMPLATE_NAME,
        description="Dataset simulado para probar el tablero de una encuesta publica.",
        category="service_quality",
        is_active=True,
        created_by_id=admin_id,
    )
    db.add(survey)
    db.flush()

    template = SurveyTemplate(
        survey_id=survey.id,
        name=DEMO_TEMPLATE_NAME,
        description="Dataset simulado para probar respuestas masivas y analytics.",
        is_active=True,
        version=1,
        status="published",
        scoring_config={"survey_code": "service_experience_demo"},
        published_at=datetime.now(UTC),
        created_by_id=admin_id,
    )
    template.questions = [
        SurveyQuestion(
            prompt="Como calificas la experiencia general?",
            helper_text="1 es muy mala y 5 excelente.",
            type=QuestionType.SCALE,
            is_required=True,
            is_active=True,
            display_order=1,
            min_value=1,
            max_value=5,
        ),
        SurveyQuestion(
            prompt="Que tan probable es que recomiendes nuestro servicio?",
            helper_text="Usa una escala de 0 a 10.",
            type=QuestionType.NPS,
            is_required=True,
            is_active=True,
            display_order=2,
            min_value=0,
            max_value=10,
        ),
        SurveyQuestion(
            prompt="La solicitud quedo resuelta?",
            helper_text="Selecciona la opcion que mejor describa tu caso.",
            type=QuestionType.SINGLE_CHOICE,
            is_required=True,
            is_active=True,
            display_order=3,
            options=["Si", "Parcialmente", "No"],
        ),
        SurveyQuestion(
            prompt="Que podriamos mejorar?",
            helper_text="Comentario opcional.",
            type=QuestionType.TEXT,
            is_required=False,
            is_active=True,
            display_order=4,
        ),
    ]
    db.add(template)
    db.flush()
    return template


def _pick_csat(rng: random.Random) -> int:
    weighted_values = [5] * 42 + [4] * 28 + [3] * 16 + [2] * 9 + [1] * 5
    return rng.choice(weighted_values)


def _pick_resolution(csat: int, rng: random.Random) -> str:
    if csat >= 5:
        pool = ["Si"] * 9 + ["Parcialmente"]
    elif csat == 4:
        pool = ["Si"] * 6 + ["Parcialmente"] * 3 + ["No"]
    elif csat == 3:
        pool = ["Si"] * 2 + ["Parcialmente"] * 5 + ["No"] * 3
    else:
        pool = ["Parcialmente"] * 3 + ["No"] * 7
    return rng.choice(pool)


def _pick_nps(csat: int, resolution: str, rng: random.Random) -> int:
    if csat == 5 and resolution == "Si":
        return rng.randint(9, 10)
    if csat >= 4 and resolution != "No":
        return rng.randint(7, 10)
    if csat == 3:
        return rng.randint(5, 8)
    return rng.randint(0, 6)


def _build_comment(csat: int, resolution: str, rng: random.Random) -> str | None:
    positives = [
        "La experiencia fue rapida y clara.",
        "Me ayudaron de forma amable y resolvieron mi caso.",
        "El proceso fue sencillo y quede satisfecho.",
        "Recibi seguimiento oportuno y buen trato.",
    ]
    neutrals = [
        "La experiencia fue correcta, aunque tomo mas tiempo del esperado.",
        "Me falto un poco mas de claridad en la explicacion.",
        "El caso avanzo, pero todavia hay margen de mejora.",
    ]
    negatives = [
        "Tuve que repetir la informacion varias veces.",
        "No quedo claro el siguiente paso y sigo con dudas.",
        "La solicitud no se resolvio en el primer contacto.",
        "Esperaba una respuesta mas rapida y precisa.",
    ]

    if csat >= 4 and rng.random() < 0.45:
        return rng.choice(positives)
    if csat == 3 and rng.random() < 0.65:
        return rng.choice(neutrals)
    if csat <= 2 or resolution == "No":
        return rng.choice(negatives)
    return None


def _random_timestamp(rng: random.Random, days_back: int) -> datetime:
    now = datetime.now(UTC)
    delta = timedelta(
        days=rng.randint(0, days_back),
        hours=rng.randint(0, 23),
        minutes=rng.randint(0, 59),
    )
    return now - delta


def _bounded_future_timestamp(
    start_at: datetime,
    rng: random.Random,
    *,
    max_days_forward: int,
    max_hours_forward: int,
) -> datetime:
    candidate = start_at + timedelta(
        days=rng.randint(0, max_days_forward),
        hours=rng.randint(0, max_hours_forward),
        minutes=rng.randint(0, 59),
    )
    now = datetime.now(UTC)
    return candidate if candidate <= now else now - timedelta(minutes=rng.randint(5, 180))


def _create_response(
    db,
    *,
    link: SurveyLink,
    template: SurveyTemplate,
    submitted_at: datetime,
    csat: int,
    nps: int,
    resolution: str,
    comment: str | None,
    respondent_name: str,
    respondent_email: str,
    respondent_phone: str,
) -> SurveyResponse:
    response = SurveyResponse(
        survey_link_id=link.id,
        template_id=template.id,
        customer_id=None,
        respondent_phone=respondent_phone,
        submitted_at=submitted_at,
        csat_score=100.0 if csat >= 4 else 0.0,
        nps_score=float(nps),
        response_metadata={
            "source": DEMO_SOURCE,
            "link_type": link.link_type,
            "respondent_name": respondent_name,
            "respondent_email": respondent_email,
            "respondent_phone": respondent_phone,
        },
    )
    db.add(response)
    db.flush()

    for question in template.questions:
        if question.type == QuestionType.SCALE:
            value = {"number": float(csat)}
        elif question.type == QuestionType.NPS:
            value = {"number": float(nps)}
        elif question.type == QuestionType.SINGLE_CHOICE:
            value = {"option": resolution}
        else:
            value = {"text": comment or ""}

        db.add(SurveyAnswer(response_id=response.id, question_id=question.id, value=value))

    return response


def seed_demo_data(seed: int, links_per_creator: int, responses_per_link: int) -> dict[str, int | str]:
    rng = random.Random(seed)
    db = SessionLocal()
    try:
        demo_users = _ensure_demo_users(db)
        _reset_demo_dataset(db)
        template = _create_demo_template(db, demo_users.admin.id)

        public_links_count = 0
        responses_count = 0
        latest_open_url = ""

        for creator_index, creator in enumerate(demo_users.creators, start=1):
            for link_index in range(links_per_creator):
                link_created_at = _random_timestamp(rng, 35)
                open_link = SurveyLink(
                    token=secrets.token_urlsafe(24),
                    template_id=template.id,
                    created_by_id=creator.id,
                    link_type=SurveyLinkType.OPEN,
                    interaction_reference=f"PUBLICA-DEMO-{creator_index}-{link_index + 1:02d}",
                    created_at=link_created_at,
                )
                db.add(open_link)
                db.flush()
                public_links_count += 1
                latest_open_url = f"{settings.frontend_url}/public/surveys/{open_link.token}"

                for response_index in range(responses_per_link):
                    csat = _pick_csat(rng)
                    resolution = _pick_resolution(csat, rng)
                    nps = _pick_nps(csat, resolution, rng)
                    comment = _build_comment(csat, resolution, rng)
                    submitted_at = _bounded_future_timestamp(
                        link_created_at,
                        rng,
                        max_days_forward=30,
                        max_hours_forward=10,
                    )
                    _create_response(
                        db,
                        link=open_link,
                        template=template,
                        submitted_at=submitted_at,
                        csat=csat,
                        nps=nps,
                        resolution=resolution,
                        comment=comment,
                        respondent_name=(
                            f"Respondente Demo {creator_index}-{link_index + 1:02d}-{response_index + 1:02d}"
                        ),
                        respondent_email=(
                            f"respondente.demo.{creator_index}.{link_index + 1:02d}.{response_index + 1:02d}"
                            "@example.com"
                        ),
                        respondent_phone=f"55{creator_index:02d}{link_index + 1:02d}{response_index + 1:06d}",
                    )
                    responses_count += 1

        db.commit()
        return {
            "template_name": template.name,
            "public_links": public_links_count,
            "responses": responses_count,
            "open_link_url": latest_open_url,
        }
    finally:
        db.close()


def main() -> None:
    args = _parse_args()
    result = seed_demo_data(
        seed=args.seed,
        links_per_creator=args.links_per_creator,
        responses_per_link=args.responses_per_link,
    )
    print("Seed completado")
    print(f"Encuesta: {result['template_name']}")
    print(f"Links publicos: {result['public_links']}")
    print(f"Respuestas creadas: {result['responses']}")
    print(f"Link de prueba: {result['open_link_url']}")


if __name__ == "__main__":
    main()
