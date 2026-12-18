import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.metrics import reset_metrics


@pytest.fixture()
def client():
    reset_metrics()
    with TestClient(app) as test_client:
        yield test_client
    reset_metrics()
