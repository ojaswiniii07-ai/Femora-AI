"""Integration Tests for Enterprise API Endpoints."""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_sync_wearable_log_sanitized():
    """Verify POST /api/v1/sync ingests log and returns sanitized labels with zero raw biometrics."""
    payload = {
        "user_id": "enterprise_user_01",
        "log": {
            "user_id": "enterprise_user_01",
            "date": "2024-03-20",
            "energy_level": 8.0,
            "mood_score": 8.5,
            "sleep_hours": 8.0,
            "symptom_severity": 0.5,
            "hrv_rmssd": 72.5,
            "deep_sleep_pct": 22.0,
            "rem_sleep_pct": 24.0,
            "temp_trough_c": 36.40,
            "speech_cadence_wpm": 160.0,
            "flow_intensity": None,
            "is_period_start": False,
        }
    }

    response = client.post("/api/v1/sync", json=payload)
    assert response.status_code == 200
    data = response.json()

    assert data["user_id"] == "enterprise_user_01"
    assert "cognitive_window" in data
    assert "cognitive_confidence" in data
    assert "infradian_phase" in data
    assert "sanitized_status" in data

    # Verify no raw biometric metrics are leaked in response
    assert "hrv_rmssd" not in data
    assert "temp_trough_c" not in data
    assert "symptom_severity" not in data


def test_calendar_recommendation_negotiations():
    """Verify POST /api/v1/calendar-recommendation returns expected label."""
    payload = {
        "user_id": "enterprise_user_01",
        "event_title": "Executive Salary & Equity Negotiation",
        "event_type": "negotiation",
        "target_date_range_days": 14,
    }

    response = client.post("/api/v1/calendar-recommendation", json=payload)
    assert response.status_code == 200
    data = response.json()

    assert data["user_id"] == "enterprise_user_01"
    assert data["event_title"] == "Executive Salary & Equity Negotiation"
    assert "Schedule Executive Salary & Equity Negotiation during High-Empathy Phase" in data["event_action"]
    assert "follicular" in data["optimal_phase"].lower()


def test_perimenopause_score_sanitized():
    """Verify GET /api/v1/perimenopause-score/{user_id} returns risk percentage without raw data exposure."""
    response = client.get("/api/v1/perimenopause-score/enterprise_user_01")
    assert response.status_code == 200
    data = response.json()

    assert data["user_id"] == "enterprise_user_01"
    assert 0.0 <= data["transition_risk_percentage"] <= 100.0
    assert "risk_category" in data
    assert "guidance_summary" in data

    # Verify raw biometrics are not present in response dictionary
    assert "temp_trough_mean_6m" not in data
    assert "hrv_rmssd_mean_6m" not in data
