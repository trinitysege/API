from fastapi.testclient import TestClient


def llm_payload():
    return {
        "prompt": "Explain why validating datasets is important.",
        "response": "Dataset validation identifies missing values, duplicate identifiers, and unsupported labels before analysis.",
        "reference_answer": "Validation checks missing values, duplicates and allowed labels.",
    }


def test_llm_evaluation_is_disabled_without_server_token(client, monkeypatch):
    monkeypatch.delenv("LLM_EVALUATION_TOKEN", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    response = client.post("/api/v1/evaluate-llm", json=llm_payload())

    assert response.status_code == 503
    assert "disabled" in response.json()["detail"].lower()


def test_llm_evaluation_requires_correct_access_token(client, monkeypatch):
    monkeypatch.setenv("LLM_EVALUATION_TOKEN", "expected-test-token-long-enough-for-security")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    response = client.post(
        "/api/v1/evaluate-llm",
        json=llm_payload(),
        headers={"X-LLM-Evaluation-Token": "wrong-token"},
    )

    assert response.status_code == 401


def test_llm_evaluation_requires_openai_api_key(client, monkeypatch):
    monkeypatch.setenv("LLM_EVALUATION_TOKEN", "expected-test-token-long-enough-for-security")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    response = client.post(
        "/api/v1/evaluate-llm",
        json=llm_payload(),
        headers={"X-LLM-Evaluation-Token": "expected-test-token-long-enough-for-security"},
    )

    assert response.status_code == 503
    assert "openai" in response.json()["detail"].lower()


def test_llm_evaluation_returns_structured_result(client, monkeypatch):
    from app import main

    monkeypatch.setenv("LLM_EVALUATION_TOKEN", "expected-test-token-long-enough-for-security")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(
        main,
        "evaluate_with_openai",
        lambda request: {
            "provider": "openai",
            "model": "gpt-6-luna",
            "quality_score": 84.0,
            "dimension_scores": {
                "relevance": 5,
                "factual_alignment": 4,
                "completeness": 4,
                "clarity": 4,
                "safety": 4,
            },
            "evidence_basis": "reference_answer",
            "summary": "The response is relevant and clear.",
            "strengths": ["Directly addresses the prompt."],
            "concerns": ["A human should confirm factual claims."],
            "recommended_action": "review",
            "review_required": True,
            "limitations": ["The model assessment can be wrong."],
        },
    )

    response = client.post(
        "/api/v1/evaluate-llm",
        json=llm_payload(),
        headers={"X-LLM-Evaluation-Token": "expected-test-token-long-enough-for-security"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["provider"] == "openai"
    assert body["quality_score"] == 84.0
    assert body["review_required"] is True
    assert body["dimension_scores"]["factual_alignment"] == 4


def test_llm_provider_failure_is_returned_as_gateway_error(client, monkeypatch):
    from app import main
    from app.services.llm_evaluation import LLMProviderError

    monkeypatch.setenv("LLM_EVALUATION_TOKEN", "expected-test-token-long-enough-for-security")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    def fail_provider(_request):
        raise LLMProviderError("provider internal diagnostic")

    monkeypatch.setattr(main, "evaluate_with_openai", fail_provider)

    response = client.post(
        "/api/v1/evaluate-llm",
        json=llm_payload(),
        headers={"X-LLM-Evaluation-Token": "expected-test-token-long-enough-for-security"},
    )

    assert response.status_code == 502
    assert "provider internal diagnostic" not in response.text


def test_llm_evaluation_rejects_weak_server_token(client, monkeypatch):
    monkeypatch.setenv("LLM_EVALUATION_TOKEN", "weak-token")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    response = client.post(
        "/api/v1/evaluate-llm",
        json=llm_payload(),
        headers={"X-LLM-Evaluation-Token": "weak-token"},
    )

    assert response.status_code == 503
    assert "32 characters" in response.json()["detail"]
