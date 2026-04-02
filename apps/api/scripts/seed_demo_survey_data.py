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
from app.models.customer import Customer
from app.models.survey import (
    Survey,
    QuestionType,
    SurveyAnswer,
    SurveyLink,
    SurveyLinkStatus,
    SurveyLinkType,
    SurveyQuestion,
    SurveyResponse,
    SurveyTemplate,
)
from app.models.user import Role, User

DEMO_TEMPLATE_NAME = "Encuesta de calidad del servicio Demo"
DEMO_CUSTOMER_PREFIX = "demo-csat-"
DEMO_SOURCE = "simulated_seed"


@dataclass
class DemoUsers:
    admin: User
    supervisor: User
    agents: list[User]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Carga una base simulada de respuestas para probar analytics.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--unique-links-per-agent", type=int, default=15)
    parser.add_argument("--open-responses-per-agent", type=int, default=12)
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
    supervisor_id: str | None = None,
) -> User:
    user = db.scalar(select(User).where(User.email == email))
    if user:
        if user.supervisor_id != supervisor_id:
            user.supervisor_id = supervisor_id
        if user.role_id != role_id:
            user.role_id = role_id
        return user

    user = User(
        email=email,
        full_name=full_name,
        password_hash=get_password_hash(password),
        role_id=role_id,
        supervisor_id=supervisor_id,
    )
    db.add(user)
    db.flush()
    return user


def _ensure_demo_users(db) -> DemoUsers:
    admin_role = _get_or_create_role(db, "admin", "Administrador")
    supervisor_role = _get_or_create_role(db, "supervisor", "Supervisor")
    agent_role = _get_or_create_role(db, "agent", "Agente")

    admin = _get_or_create_user(
        db,
        email="admin.demo.analytics@atc.example.com",
        full_name="Admin Demo Analytics",
        password="Admin123!",
        role_id=admin_role.id,
    )
    supervisor = _get_or_create_user(
        db,
        email="supervisor.demo.analytics@atc.example.com",
        full_name="Supervisor Demo Analytics",
        password="Supervisor123!",
        role_id=supervisor_role.id,
    )

    agents = [
        _get_or_create_user(
            db,
            email="agente.norte.demo@atc.example.com",
            full_name="Agente Norte",
            password="Agente123!",
            role_id=agent_role.id,
            supervisor_id=supervisor.id,
        ),
        _get_or_create_user(
            db,
            email="agente.centro.demo@atc.example.com",
            full_name="Agente Centro",
            password="Agente123!",
            role_id=agent_role.id,
            supervisor_id=supervisor.id,
        ),
        _get_or_create_user(
            db,
            email="agente.sur.demo@atc.example.com",
            full_name="Agente Sur",
            password="Agente123!",
            role_id=agent_role.id,
            supervisor_id=supervisor.id,
        ),
    ]
    db.flush()
    return DemoUsers(admin=admin, supervisor=supervisor, agents=agents)


def _reset_demo_dataset(db) -> None:
    demo_template = db.scalar(select(SurveyTemplate).where(SurveyTemplate.name == DEMO_TEMPLATE_NAME))
    if not demo_template:
        return
    demo_survey = db.get(Survey, demo_template.survey_id)

    demo_link_ids = db.scalars(select(SurveyLink.id).where(SurveyLink.template_id == demo_template.id)).all()
    demo_response_ids = db.scalars(select(SurveyResponse.id).where(SurveyResponse.template_id == demo_template.id)).all()

    if demo_response_ids:
        db.execute(delete(SurveyAnswer).where(SurveyAnswer.response_id.in_(demo_response_ids)))
        db.execute(delete(SurveyResponse).where(SurveyResponse.id.in_(demo_response_ids)))
    if demo_link_ids:
        db.execute(delete(SurveyLink).where(SurveyLink.id.in_(demo_link_ids)))

    db.execute(delete(SurveyQuestion).where(SurveyQuestion.template_id == demo_template.id))
    db.delete(demo_template)
    if demo_survey:
        db.delete(demo_survey)
    db.execute(delete(Customer).where(Customer.external_ref.like(f"{DEMO_CUSTOMER_PREFIX}%")))
    db.flush()


def _create_demo_template(db, admin_id: str) -> SurveyTemplate:
    survey = Survey(
        code="service-quality-demo",
        name=DEMO_TEMPLATE_NAME,
        description="Dataset simulado para probar el tablero de calidad del servicio.",
        category="service_quality",
        is_active=True,
        created_by_id=admin_id,
    )
    db.add(survey)
    db.flush()

    template = SurveyTemplate(
        survey_id=survey.id,
        name=DEMO_TEMPLATE_NAME,
        description="Dataset simulado para probar el tablero de calidad del servicio.",
        is_active=True,
        version=1,
        status="published",
        scoring_config={"survey_code": "service_quality_demo"},
        published_at=datetime.now(UTC),
        created_by_id=admin_id,
    )
    template.questions = [
        SurveyQuestion(
            prompt="¿Cómo calificas la atención recibida?",
            helper_text="1 es muy mala y 5 excelente.",
            type=QuestionType.SCALE,
            is_required=True,
            is_active=True,
            display_order=1,
            min_value=1,
            max_value=5,
        ),
        SurveyQuestion(
            prompt="¿Qué tan probable es que recomiendes nuestro servicio?",
            helper_text="Usa una escala de 0 a 10.",
            type=QuestionType.NPS,
            is_required=True,
            is_active=True,
            display_order=2,
            min_value=0,
            max_value=10,
        ),
        SurveyQuestion(
            prompt="¿Tu solicitud quedó resuelta?",
            helper_text="Selecciona la opción que mejor describa tu caso.",
            type=QuestionType.SINGLE_CHOICE,
            is_required=True,
            is_active=True,
            display_order=3,
            options=["Sí", "Parcialmente", "No"],
        ),
        SurveyQuestion(
            prompt="¿Qué podríamos mejorar?",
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
        pool = ["Sí"] * 9 + ["Parcialmente"]
    elif csat == 4:
        pool = ["Sí"] * 6 + ["Parcialmente"] * 3 + ["No"]
    elif csat == 3:
        pool = ["Sí"] * 2 + ["Parcialmente"] * 5 + ["No"] * 3
    else:
        pool = ["Parcialmente"] * 3 + ["No"] * 7
    return rng.choice(pool)


def _pick_nps(csat: int, resolution: str, rng: random.Random) -> int:
    if csat == 5 and resolution == "Sí":
        return rng.randint(9, 10)
    if csat >= 4 and resolution != "No":
        return rng.randint(7, 10)
    if csat == 3:
        return rng.randint(5, 8)
    return rng.randint(0, 6)


def _build_comment(csat: int, resolution: str, rng: random.Random) -> str | None:
    positives = [
        "La atención fue rápida y clara.",
        "Me ayudaron de forma amable y resolvieron mi caso.",
        "El proceso fue sencillo y quedé satisfecho.",
        "Recibí seguimiento oportuno y buen trato.",
    ]
    neutrals = [
        "La atención fue correcta, aunque tomó más tiempo del esperado.",
        "Me faltó un poco más de claridad en la explicación.",
        "El caso avanzó, pero todavía hay margen de mejora.",
    ]
    negatives = [
        "Tuve que repetir la información varias veces.",
        "No quedó claro el siguiente paso y sigo con dudas.",
        "La solicitud no se resolvió en el primer contacto.",
        "Esperaba una respuesta más rápida y precisa.",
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
    delta = timedelta(days=rng.randint(0, days_back), hours=rng.randint(0, 23), minutes=rng.randint(0, 59))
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


def _create_unique_customer(db, index: int) -> Customer:
    customer = Customer(
        full_name=f"Cliente Demo {index:03d}",
        email=f"cliente.demo.{index:03d}@example.com",
        phone=f"+5255000{index:04d}",
        external_ref=f"{DEMO_CUSTOMER_PREFIX}{index:03d}",
    )
    db.add(customer)
    db.flush()
    return customer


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
    respondent_name: str | None = None,
    respondent_email: str | None = None,
) -> SurveyResponse:
    response = SurveyResponse(
        survey_link_id=link.id,
        template_id=template.id,
        customer_id=link.customer_id,
        submitted_at=submitted_at,
        csat_score=100.0 if csat >= 4 else 0.0,
        nps_score=float(nps),
        response_metadata={
            "source": DEMO_SOURCE,
            "link_type": link.link_type,
            "respondent_name": respondent_name,
            "respondent_email": respondent_email,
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
            text = comment or ""
            value = {"text": text}

        db.add(SurveyAnswer(response_id=response.id, question_id=question.id, value=value))

    return response


def seed_demo_data(seed: int, unique_links_per_agent: int, open_responses_per_agent: int) -> dict[str, int | str]:
    rng = random.Random(seed)
    db = SessionLocal()
    try:
        demo_users = _ensure_demo_users(db)
        _reset_demo_dataset(db)
        template = _create_demo_template(db, demo_users.admin.id)

        unique_links_count = 0
        open_links_count = 0
        responses_count = 0
        customers_count = 0
        latest_open_url = ""

        customer_index = 1
        for agent_index, agent in enumerate(demo_users.agents, start=1):
            open_link_created_at = _random_timestamp(rng, 35)
            open_link = SurveyLink(
                token=secrets.token_urlsafe(24),
                template_id=template.id,
                created_by_id=agent.id,
                link_type=SurveyLinkType.OPEN,
                interaction_reference=f"CSAT-DEMO-CANAL-{agent_index}",
                created_at=open_link_created_at,
            )
            db.add(open_link)
            db.flush()
            open_links_count += 1
            latest_open_url = f"{settings.frontend_url}/public/surveys/{open_link.token}"

            for response_index in range(open_responses_per_agent):
                csat = _pick_csat(rng)
                resolution = _pick_resolution(csat, rng)
                nps = _pick_nps(csat, resolution, rng)
                comment = _build_comment(csat, resolution, rng)
                submitted_at = _bounded_future_timestamp(
                    open_link_created_at,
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
                    respondent_name=f"Respondente Demo {agent_index}-{response_index + 1:02d}",
                    respondent_email=f"respondente.demo.{agent_index}.{response_index + 1:02d}@example.com",
                )
                responses_count += 1

            for _ in range(unique_links_per_agent):
                customer = _create_unique_customer(db, customer_index)
                customer_index += 1
                customers_count += 1

                link_created_at = _random_timestamp(rng, 30)
                unique_link = SurveyLink(
                    token=secrets.token_urlsafe(24),
                    template_id=template.id,
                    created_by_id=agent.id,
                    customer_id=customer.id,
                    link_type=SurveyLinkType.UNIQUE,
                    interaction_reference=f"CASO-DEMO-{agent_index}-{customer_index:03d}",
                    created_at=link_created_at,
                )
                db.add(unique_link)
                db.flush()
                unique_links_count += 1

                should_respond = rng.random() < 0.68
                if not should_respond:
                    continue

                csat = _pick_csat(rng)
                resolution = _pick_resolution(csat, rng)
                nps = _pick_nps(csat, resolution, rng)
                comment = _build_comment(csat, resolution, rng)
                submitted_at = _bounded_future_timestamp(
                    link_created_at,
                    rng,
                    max_days_forward=3,
                    max_hours_forward=23,
                )
                _create_response(
                    db,
                    link=unique_link,
                    template=template,
                    submitted_at=submitted_at,
                    csat=csat,
                    nps=nps,
                    resolution=resolution,
                    comment=comment,
                )
                unique_link.status = SurveyLinkStatus.RESPONDED
                responses_count += 1

        db.commit()
        return {
            "template_name": template.name,
            "unique_links": unique_links_count,
            "open_links": open_links_count,
            "customers": customers_count,
            "responses": responses_count,
            "open_link_url": latest_open_url,
        }
    finally:
        db.close()


def main() -> None:
    args = _parse_args()
    result = seed_demo_data(
        seed=args.seed,
        unique_links_per_agent=args.unique_links_per_agent,
        open_responses_per_agent=args.open_responses_per_agent,
    )
    print("Seed completado")
    print(f"Encuesta: {result['template_name']}")
    print(f"Links unicos: {result['unique_links']}")
    print(f"Links reutilizables: {result['open_links']}")
    print(f"Clientes demo: {result['customers']}")
    print(f"Respuestas creadas: {result['responses']}")
    print(f"Link de prueba: {result['open_link_url']}")


if __name__ == "__main__":
    main()
