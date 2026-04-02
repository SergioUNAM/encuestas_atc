from __future__ import annotations

from fastapi.testclient import TestClient


def auth_headers(client: TestClient, email: str = "admin@test.example.com", password: str = "Admin123!") -> dict[str, str]:
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def create_template(client: TestClient, headers: dict[str, str]) -> str:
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
    return response.json()["id"]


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


def test_public_survey_submission_and_metrics(client: TestClient):
    admin_headers = auth_headers(client)
    template_id = create_template(client, admin_headers)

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


def test_response_listing_visible_for_supervisor(client: TestClient):
    admin_headers = auth_headers(client)
    template_id = create_template(client, admin_headers)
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
