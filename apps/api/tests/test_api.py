from __future__ import annotations

from datetime import UTC, datetime, timedelta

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


def test_public_survey_rejects_expired_link(client: TestClient):
    admin_headers = auth_headers(client)
    template = create_template(client, admin_headers)
    expired_at = (datetime.now(UTC) - timedelta(hours=1)).isoformat()

    link = client.post(
        "/api/v1/survey-links",
        headers=admin_headers,
        json={
            "template_id": template["id"],
            "interaction_reference": "EXP-1",
            "expires_at": expired_at,
        },
    )
    assert link.status_code == 201

    public_get = client.get(f"/api/v1/public/surveys/{link.json()['token']}")
    assert public_get.status_code == 400
    assert public_get.json()["detail"] == "La encuesta expiro"


def test_public_survey_submission_and_metrics(client: TestClient):
    admin_headers = auth_headers(client)
    template = create_template(client, admin_headers)
    template_id = template["id"]

    link = client.post(
        "/api/v1/survey-links",
        headers=admin_headers,
        json={"template_id": template_id, "interaction_reference": "CALL-1"},
    )
    assert link.status_code == 201
    assert link.json()["link_type"] == "open"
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
    assert "response_rate" not in summary
    assert "links_by_type" not in dashboard.json()
    assert "links_by_status" not in dashboard.json()


def test_open_link_allows_multiple_responses_without_customer(client: TestClient):
    admin_headers = auth_headers(client)
    template = create_template(client, admin_headers)
    template_id = template["id"]

    link = client.post(
        "/api/v1/survey-links",
        headers=admin_headers,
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
    assert survey.json()["recipient_name"] is None
    assert survey.json()["link_type"] == "open"

    first_response = client.post(
        f"/api/v1/public/surveys/{link.json()['token']}/responses",
        json={
            "respondent_name": "Ana Cliente",
            "respondent_email": "ana@example.com",
            "respondent_phone": "5512345678",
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
    assert "response_rate" not in summary

    responses = client.get("/api/v1/responses?search=CSAT-ABIERTO", headers=admin_headers)
    assert responses.status_code == 200
    assert len(responses.json()) == 2
    assert responses.json()[0]["respondent_name"] in {"Ana Cliente", "Luis Cliente"}
    assert responses.json()[0]["link_type"] == "open"
    phone_search = client.get("/api/v1/responses?search=5512345678", headers=admin_headers)
    assert phone_search.status_code == 200
    assert len(phone_search.json()) == 1
    assert phone_search.json()[0]["respondent_phone"] == "5512345678"


def test_dashboard_can_filter_by_template(client: TestClient):
    admin_headers = auth_headers(client)
    template = create_template(client, admin_headers)
    template_id = template["id"]

    link = client.post(
        "/api/v1/survey-links",
        headers=admin_headers,
        json={"template_id": template_id, "interaction_reference": "FILTER-1"},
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


def test_link_creation_defaults_to_open_without_customer(client: TestClient):
    admin_headers = auth_headers(client)
    template = create_template(client, admin_headers)

    response = client.post(
        "/api/v1/survey-links",
        headers=admin_headers,
        json={"template_id": template["id"]},
    )

    assert response.status_code == 201
    assert response.json()["link_type"] == "open"
    assert response.json()["customer_id"] is None


def test_link_can_be_updated_for_expiration_and_reference(client: TestClient):
    admin_headers = auth_headers(client)
    template = create_template(client, admin_headers)
    link = client.post(
        "/api/v1/survey-links",
        headers=admin_headers,
        json={"template_id": template["id"]},
    )
    assert link.status_code == 201

    updated_at = (datetime.now(UTC) + timedelta(days=3)).isoformat()
    response = client.patch(
        f"/api/v1/survey-links/{link.json()['id']}",
        headers=admin_headers,
        json={
            "interaction_reference": "ABRIL-2026",
            "expires_at": updated_at,
        },
    )

    assert response.status_code == 200
    assert response.json()["interaction_reference"] == "ABRIL-2026"
    assert datetime.fromisoformat(response.json()["expires_at"]) == datetime.fromisoformat(
        updated_at,
    ).replace(tzinfo=None)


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
