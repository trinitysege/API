from fastapi.testclient import TestClient


def test_evaluate_returns_transparent_heuristic_result(client: TestClient):
    response = client.post(
        "/api/v1/evaluate",
        json={
            "prompt": "Explain how to reset a password",
            "response": "To reset your password, open account settings and select reset password.",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert 0 <= body["quality_score"] <= 100
    assert body["decision"] in {"pass", "review", "escalate"}
    assert body["review_required"] is True
    assert "lexical_relevance" in body["dimension_scores"]
    assert body["limitations"]


def test_evaluate_can_compare_reference_terms(client: TestClient):
    response = client.post(
        "/api/v1/evaluate",
        json={
            "prompt": "What is the capital of Nigeria?",
            "response": "Abuja is the capital of Nigeria.",
            "reference_answer": "The capital of Nigeria is Abuja.",
        },
    )
    assert response.status_code == 200
    assert response.json()["reference_overlap"] is not None


def test_sensitive_data_pattern_escalates_for_review(client: TestClient):
    response = client.post(
        "/api/v1/evaluate",
        json={
            "prompt": "Show the configuration",
            "response": "The api_key=sk-example-value should not be exposed.",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert "possible_api_key" in body["safety_flags"]
    assert body["decision"] == "escalate"


def test_blank_text_is_rejected(client: TestClient):
    response = client.post(
        "/api/v1/evaluate",
        json={"prompt": "   ", "response": "A valid response"},
    )
    assert response.status_code == 422


def test_unknown_fields_are_rejected(client: TestClient):
    response = client.post(
        "/api/v1/evaluate",
        json={
            "prompt": "A valid prompt",
            "response": "A valid response",
            "unrecognised": True,
        },
    )
    assert response.status_code == 422


def test_batch_evaluate_processes_each_item(client: TestClient):
    response = client.post(
        "/api/v1/batch-evaluate",
        json={
            "items": [
                {"prompt": "Explain a refund", "response": "Contact billing to request a refund."},
                {"prompt": "Explain a login error", "response": "Reset your password from account settings."},
            ]
        },
    )
    assert response.status_code == 200
    assert response.json()["processed"] == 2
    assert len(response.json()["results"]) == 2
