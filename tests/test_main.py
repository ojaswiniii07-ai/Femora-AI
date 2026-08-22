"""Project Femora - FastAPI Integration & Unit Tests."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import CryptoService

client = TestClient(app)


def test_root_endpoint():
    """Verify root endpoint responds with status and docs URL."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["project"] == "Project Femora"
    assert data["status"] == "online"
    assert "docs" in data


def test_health_check():
    """Verify health check endpoint returns status and frameworks list."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "frameworks" in data
    assert isinstance(data["frameworks"], dict)


def test_data_summary_endpoint():
    """Verify pandas-based statistical summary endpoint."""
    payload = {
        "data": [
            {"score": 10.0, "age": 25},
            {"score": 20.0, "age": 35},
            {"score": 30.0, "age": 45},
        ]
    }
    response = client.post("/api/v1/data/summary", json=payload)
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["row_count"] == 3
    assert res_data["column_count"] == 2
    assert "score" in res_data["summary_stats"]
    assert res_data["summary_stats"]["score"]["mean"] == 20.0


def test_predict_endpoint_torch():
    """Verify ML inference endpoint with PyTorch backend."""
    payload = {
        "model_name": "femora_classifier_v1",
        "features": [0.1, 0.2, 0.3],
        "framework": "torch",
    }
    response = client.post("/api/v1/predict", json=payload)
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["model_name"] == "femora_classifier_v1"
    assert len(res_data["prediction"]) == 3
    assert res_data["execution_time_ms"] >= 0


def test_crypto_encryption_and_decryption():
    """Verify cryptographic encryption endpoint and decryption cycle."""
    raw_text = "Femora-Secure-Token-12345"
    response = client.post("/api/v1/crypto/encrypt", json={"payload": raw_text})
    assert response.status_code == 200
    data = response.json()
    assert "ciphertext_base64" in data
    assert "key_base64" in data

    decrypted = CryptoService.decrypt_payload(data["ciphertext_base64"], data["key_base64"])
    assert decrypted == raw_text
