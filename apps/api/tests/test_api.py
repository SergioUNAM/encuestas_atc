from __future__ import annotations

from fastapi.testclient import TestClient


def auth_headers(client: TestClient, email: str = "admin@test.example.com", password: str = "Admin123!") -> dict[str, str]:
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def create_template(client: TestClient, headers: dict[str, str]) -> dict:
    payload = {
        "name": "Encuesta QA",
        "description": "Post llamada",
        "is_active": True,
        "version": 1,
        "scoring_config": {},
        "questions": [
            {
                "prompt": "Como calificas la atencion?",
                "helper_text": "1 malo, 5 excelente",
                "type": "scale",
                "is_required": True,
                "is_active": True,
                "display_order": 1,
                "options": None,
                "min_value": 1,
                "max_value": 5,
            },
            {
                "prompt": "Recomendarias el servicio?",
                "helper_text": "0 a 10",
                "type": "nps",
                "is_required": True,
                "is_active": True,
                "display_order": 2,
                "options": None,
                "min_value": 0,
                "max_value": 10,
            },
            {
                "prompt": "Comentario",
                "helper_text": None,
                "type": "text",
                "is_required": False,
                "is_active": True,
                "display_order": 3,
                "options": None,
                "min_value": None,
                "max_value": None,
            },
        ],
    }
    response = client.post("/api/v1/survey-templates", headers=headers, json=payload)
    assert response.status_code == 201
    return response.json()


def test_auth_login_me(client: TestClient):
    login = client.post("/api/v1/auth/login", json={"email": "admin@test.example.com", "password": "Admin123!"})
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["role"] == "admin"


def test_template_validation(client: TestClient):
    headers = auth_headers(client)
    response = client.post(
        "/api/v1/survey-templates",
        headers=headers,
        json={
            "name": "Encuesta invalida",
            "description": "",
            "is_active": True,
            "version": 1,
            "scoring_config": {},
            "questions": [
                {
                    "prompt": "Como estuvo?",
                    "helper_text": "",
                    "type": "single_choice",
                    "is_required": True,
                    "is_active": True,
                    "display_order": 1,
                    "options": [],
                    "min_value": None,
                    "max_value": None,
                }
            ],
        },
    )
    assert response.status_code == 422


def test_public_survey_returns_not_found_for_unknown_token(client: TestClient):
    response = client.get("/api/v1/public/surveys/token-inexistente")
    assert response.status_code == 404
    assert response.json()["detail"] == "Encuesta no encontrada"


def test_agent_cannot_create_template(client: TestClient):
    agent_headers = auth_headers(client, "agente@test.example.com", "Agente123!")
    response = client.post(
        "/api/v1/survey-templates",
        headers=agent_headers,
        json={
            "name": "Encuesta restringida",
            "description": "Solo admin",
            "is_active": True,
            "version": 1,
            "scoring_config": {},
            "questions": [
                {
                    "prompt": "Como estuvo?",
                    "helper_text": None,
                    "type": "scale",
                    "is_required": True,
                    "is_active": True,
                    "display_order": 1,
                    "options": None,
                    "min_value": 1,
                    "max_value": 5,
                }
            ],
        },
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Sin permisos"


def test_public_survey_submission_and_metrics(client: TestClient):
    admin_headers = auth_headers(client)
    template = create_template(client, admin_headers)
    template_id = template["id"]

    customer = client.post(
        "/api/v1/customers",
        headers=admin_headers,
        json={"full_name": "Cliente Uno", "email": "cliente@test.example.com", "phone": "555", "external_ref": "CRM-1"},
    )
    assert customer.status_code == 200
    customer_id = customer.json()["id"]

    agent_headers = auth_headers(client, "agente@test.example.com", "Agente123!")
    link = client.post(
        "/api/v1/survey-links",
        headers=agent_headers,
        json={"customer_id": customer_id, "template_id": template_id, "interaction_reference": "CALL-1"},
    )
    assert link.status_code == 201
    token = link.json()["token"]

    public_get = client.get(f"/api/v1/public/surveys/{token}")
    assert public_get.status_code == 200

    public_submit = client.post(
        f"/api/v1/public/surveys/{token}/responses",
        json={
            "answers": [
                {"question_id": public_get.json()["questions"][0]["id"], "value": 5},
                {"question_id": public_get.json()["questions"][1]["id"], "value": 9},
                {"question_id": public_get.json()["questions"][2]["id"], "value": "Todo bien"},
            ]
        },
    )
    assert public_submit.status_code == 201

    dashboard = client.get("/api/v1/dashboard", headers=admin_headers)
    assert dashboard.status_code == 200
    summary = dashboard.json()["summary"]
    assert summary["total_links"] == 1
    assert summary["total_responses"] == 1
    assert summary["response_rate"] == 100.0


def test_open_link_allows_multiple_responses_without_customer(client: TestClient):
    admin_headers = auth_headers(client)
    template = create_template(client, admin_headers)
    template_id = template["id"]

    agent_headers = auth_headers(client, "agente@test.example.com", "Agente123!")
    link = client.post(
        "/api/v1/survey-links",
        headers=agent_headers,
        json={
            "template_id": template_id,
            "link_type": "open",
            "interaction_reference": "CSAT-ABIERTO",
        },
    )
    assert link.status_code == 201
    assert link.json()["customer_id"] is None
    assert link.json()["link_type"] == "open"

    survey = client.get(f"/api/v1/public/surveys/{link.json()['token']}")
    assert survey.status_code == 200
    assert survey.json()["customer_name"] is None
    assert survey.json()["link_type"] == "open"

    first_response = client.post(
        f"/api/v1/public/surveys/{link.json()['token']}/responses",
        json={
            "respondent_name": "Ana Cliente",
            "respondent_email": "ana@example.com",
            "answers": [
                {"question_id": survey.json()["questions"][0]["id"], "value": 5},
                {"question_id": survey.json()["questions"][1]["id"], "value": 10},
                {"question_id": survey.json()["questions"][2]["id"], "value": "Excelente atencion"},
            ],
        },
    )
    assert first_response.status_code == 201

    second_response = client.post(
        f"/api/v1/public/surveys/{link.json()['token']}/responses",
        json={
            "respondent_name": "Luis Cliente",
            "answers": [
                {"question_id": survey.json()["questions"][0]["id"], "value": 4},
                {"question_id": survey.json()["questions"][1]["id"], "value": 8},
            ],
        },
    )
    assert second_response.status_code == 201

    dashboard = client.get("/api/v1/dashboard", headers=admin_headers)
    assert dashboard.status_code == 200
    summary = dashboard.json()["summary"]
    assert summary["total_links"] == 1
    assert summary["total_responses"] == 2
    assert summary["response_rate"] == 100.0

    responses = client.get("/api/v1/responses?search=CSAT-ABIERTO", headers=admin_headers)
    assert responses.status_code == 200
    assert len(responses.json()) == 2
    assert responses.json()[0]["customer_name"] in {"Ana Cliente", "Luis Cliente"}


def test_response_listing_visible_for_supervisor(client: TestClient):
    admin_headers = auth_headers(client)
    template = create_template(client, admin_headers)
    template_id = template["id"]
    customer = client.post(
        "/api/v1/customers",
        headers=admin_headers,
        json={"full_name": "Cliente Dos", "email": "cliente2@test.example.com"},
    )
    agent_headers = auth_headers(client, "agente@test.example.com", "Agente123!")
    link = client.post(
        "/api/v1/survey-links",
        headers=agent_headers,
        json={"customer_id": customer.json()["id"], "template_id": template_id, "interaction_reference": "CALL-2"},
    )
    survey = client.get(f"/api/v1/public/surveys/{link.json()['token']}")
    client.post(
        f"/api/v1/public/surveys/{link.json()['token']}/responses",
        json={
            "answers": [
                {"question_id": survey.json()["questions"][0]["id"], "value": 4},
                {"question_id": survey.json()["questions"][1]["id"], "value": 8},
            ]
        },
    )

    supervisor_headers = auth_headers(client, "supervisor@test.example.com", "Supervisor123!")
    responses = client.get("/api/v1/responses?search=CALL-2", headers=supervisor_headers)
    assert responses.status_code == 200
    assert len(responses.json()) == 1


def test_dashboard_can_filter_by_template(client: TestClient):
    admin_headers = auth_headers(client)
    template = create_template(client, admin_headers)
    template_id = template["id"]

    customer = client.post(
        "/api/v1/customers",
        headers=admin_headers,
        json={"full_name": "Cliente Filtro", "email": "filtro@test.example.com"},
    )
    assert customer.status_code == 200

    agent_headers = auth_headers(client, "agente@test.example.com", "Agente123!")
    link = client.post(
        "/api/v1/survey-links",
        headers=agent_headers,
        json={"customer_id": customer.json()["id"], "template_id": template_id, "interaction_reference": "FILTER-1"},
    )
    assert link.status_code == 201

    survey = client.get(f"/api/v1/public/surveys/{link.json()['token']}")
    assert survey.status_code == 200

    submitted = client.post(
        f"/api/v1/public/surveys/{link.json()['token']}/responses",
        json={
            "answers": [
                {"question_id": survey.json()["questions"][0]["id"], "value": 5},
                {"question_id": survey.json()["questions"][1]["id"], "value": 9},
            ]
        },
    )
    assert submitted.status_code == 201

    dashboard = client.get(f"/api/v1/dashboard?template_id={template_id}", headers=admin_headers)
    assert dashboard.status_code == 200
    summary = dashboard.json()["summary"]
    assert summary["total_links"] == 1
    assert summary["total_responses"] == 1
    questions = dashboard.json()["questions"]
    assert len(questions) == 3
    assert questions[0]["prompt"] == "Como calificas la atencion?"
    assert questions[0]["responses_count"] == 1
    assert questions[0]["average_score"] == 5.0
    assert questions[0]["breakdown"][-1]["label"] == "5"
    assert questions[0]["breakdown"][-1]["count"] == 1


def test_surveys_list_exposes_business_entity_and_latest_version(client: TestClient):
    admin_headers = auth_headers(client)
    template = create_template(client, admin_headers)

    response = client.get("/api/v1/surveys", headers=admin_headers)
    assert response.status_code == 200
    survey = next(item for item in response.json() if item["id"] == template["survey_id"])
    assert survey["name"] == "Encuesta QA"
    assert survey["latest_template_id"] == template["id"]
    assert survey["latest_version"] == 1
    assert survey["versions_count"] == 1
