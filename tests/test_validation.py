from fastapi.testclient import TestClient


def test_dataset_validation_identifies_invalid_rows(client: TestClient):
    response = client.post(
        "/api/v1/validate-dataset",
        json={
            "records": [
                {"record_id": "R-001", "text": "Please refund my payment.", "label": "billing"},
                {"record_id": "R-002", "text": "", "label": "billing"},
                {"record_id": "R-003", "text": "The app crashes.", "label": "unknown"},
            ]
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["records_checked"] == 3
    assert body["valid_records"] == 1
    assert body["invalid_records"] == 2
    assert body["quality_percentage"] == 33.3
    assert {issue["code"] for issue in body["issues"]} >= {"empty_text", "unsupported_label"}


def test_dataset_validation_detects_duplicate_ids(client: TestClient):
    response = client.post(
        "/api/v1/validate-dataset",
        json={
            "records": [
                {"record_id": "DUP-1", "text": "First record", "label": "other"},
                {"record_id": "DUP-1", "text": "Second record", "label": "other"},
            ]
        },
    )
    assert response.status_code == 200
    assert any(issue["code"] == "duplicate_record_id" for issue in response.json()["issues"])


def test_dataset_validation_rejects_empty_request(client: TestClient):
    response = client.post("/api/v1/validate-dataset", json={"records": []})
    assert response.status_code == 422


def test_health_and_metrics(client: TestClient):
    assert client.get("/health").json()["status"] == "ok"
    client.post(
        "/api/v1/annotate",
        json={"text": "I need a refund."},
    )
    metrics = client.get("/api/v1/metrics").json()
    assert metrics["annotate"] == 1
