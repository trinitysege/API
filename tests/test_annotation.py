from fastapi.testclient import TestClient


def test_annotation_suggests_billing_label(client: TestClient):
    response = client.post(
        "/api/v1/annotate",
        json={"record_id": "T-100", "text": "I was charged twice and need a refund."},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["suggested_label"] == "billing"
    assert body["record_id"] == "T-100"
    assert body["requires_human_review"] is True


def test_annotation_falls_back_to_other(client: TestClient):
    response = client.post(
        "/api/v1/annotate",
        json={"text": "The weather is pleasant today."},
    )
    assert response.status_code == 200
    assert response.json()["suggested_label"] == "other"


def test_batch_annotation(client: TestClient):
    response = client.post(
        "/api/v1/batch-annotate",
        json={
            "records": [
                {"record_id": "A-1", "text": "I cannot log in to my account."},
                {"record_id": "A-2", "text": "Please refund my invoice."},
            ]
        },
    )
    assert response.status_code == 200
    assert response.json()["processed"] == 2
    assert response.json()["results"][0]["suggested_label"] == "account_access"
    assert response.json()["results"][1]["suggested_label"] == "billing"


def test_annotation_rejects_whitespace(client: TestClient):
    response = client.post("/api/v1/annotate", json={"text": "   "})
    assert response.status_code == 422
