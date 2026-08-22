"""Project Femora - End-to-End Privacy Verification Test Suite.

Verifies end-to-end HTTP pipeline across:
- POST /api/v1/sync
- POST /api/v1/calendar-recommendation
- GET /api/v1/perimenopause-score/{user_id}

Strictly asserts 200 OK status codes and proves that enterprise systems receive
sanitized labels ONLY — never raw biometric or personal health data.
"""

from datetime import date, timedelta
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.ingestion.schemas import DailyLog
from app.ingestion import store

client = TestClient(app)

RAW_BIOMETRIC_FIELDS = [
    "hrv_rmssd",
    "temp_trough_c",
    "sleep_hours",
    "deep_sleep_pct",
    "rem_sleep_pct",
    "speech_cadence_wpm",
    "symptom_severity",
    "energy_level",
    "mood_score",
    "notes",
]


@pytest.fixture(autouse=True)
def setup_e2e_user_history():
    """Populate 30 days of baseline history for e2e_user_femora."""
    store.clear_all()
    start = date(2024, 1, 1)

    for i in range(30):
        c_date = start + timedelta(days=i)
        log = DailyLog(
            user_id="e2e_user_femora",
            date=c_date,
            energy_level=6.5 + (i % 3) * 0.5,
            mood_score=7.0 + (i % 2) * 0.5,
            sleep_hours=7.5,
            symptom_severity=1.5,
            hrv_rmssd=65.0 + (i % 5) * 2.0,
            deep_sleep_pct=21.0,
            rem_sleep_pct=23.0,
            temp_trough_c=36.40 + (0.40 if i >= 14 else 0.0),
            speech_cadence_wpm=155.0,
            flow_intensity=3 if i in (0, 1) else None,
            is_period_start=(i == 0),
        )
        store.append_log(log)

    yield
    store.clear_all()


def test_e2e_sync_sanitized_label_privacy():
    """E2E Test: POST /api/v1/sync returns 200 OK and sanitized labels with ZERO raw biometric data leakage."""
    payload = {
        "user_id": "e2e_user_femora",
        "log": {
            "user_id": "e2e_user_femora",
            "date": "2024-01-31",
            "energy_level": 7.5,
            "mood_score": 8.0,
            "sleep_hours": 8.0,
            "symptom_severity": 1.0,
            "hrv_rmssd": 72.0,
            "deep_sleep_pct": 22.5,
            "rem_sleep_pct": 24.0,
            "temp_trough_c": 36.45,
            "speech_cadence_wpm": 158.0,
            "flow_intensity": None,
            "is_period_start": False,
            "notes": "Highly sensitive private note regarding fatigue.",
        }
    }

    response = client.post("/api/v1/sync", json=payload)
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}: {response.text}"

    data = response.json()
    print("\n--- E2E POST /api/v1/sync Response Output ---")
    print(data)

    # 1. Verify required sanitized enterprise fields
    assert data["user_id"] == "e2e_user_femora"
    assert data["cognitive_window"] in ["Peak Energy", "High Focus", "Empathy/Meetings", "Low Energy", "Full Rest"]
    assert 0.0 <= data["cognitive_confidence"] <= 1.0
    assert data["infradian_phase"] in ["menstrual", "follicular", "ovulatory", "luteal", "unknown"]
    assert data["infradian_cycle_day"] == 31
    assert "sanitized_status" in data

    # 2. STRICT PRIVACY ASSERTION: No raw biometric or notes data present
    for raw_field in RAW_BIOMETRIC_FIELDS:
        assert raw_field not in data, f"PRIVACY LEAK DISCOVERED! Raw field '{raw_field}' found in /sync response!"


def test_e2e_calendar_recommendation_label():
    """E2E Test: POST /api/v1/calendar-recommendation returns 200 OK and scheduling action labels."""
    payload = {
        "user_id": "e2e_user_femora",
        "event_title": "High-Stakes M&A Negotiation",
        "event_type": "negotiation",
        "target_date_range_days": 14,
    }

    response = client.post("/api/v1/calendar-recommendation", json=payload)
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}: {response.text}"

    data = response.json()
    print("\n--- E2E POST /api/v1/calendar-recommendation Response Output ---")
    print(data)

    assert data["user_id"] == "e2e_user_femora"
    assert data["event_title"] == "High-Stakes M&A Negotiation"
    assert "Schedule High-Stakes M&A Negotiation during High-Empathy Phase" in data["event_action"]
    assert "follicular" in data["optimal_phase"].lower()
    assert "Empathy" in data["cognitive_capacity_match"]

    # Verify privacy boundary
    for raw_field in RAW_BIOMETRIC_FIELDS:
        assert raw_field not in data, f"PRIVACY LEAK DISCOVERED! Raw field '{raw_field}' found in /calendar-recommendation!"


def test_e2e_perimenopause_score_privacy():
    """E2E Test: GET /api/v1/perimenopause-score/{user_id} returns 200 OK and sanitized risk score."""
    response = client.get("/api/v1/perimenopause-score/e2e_user_femora")
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}: {response.text}"

    data = response.json()
    print("\n--- E2E GET /api/v1/perimenopause-score Response Output ---")
    print(data)

    assert data["user_id"] == "e2e_user_femora"
    assert 0.0 <= data["transition_risk_percentage"] <= 100.0
    assert "risk_category" in data
    assert "guidance_summary" in data

    # Verify privacy boundary
    for raw_field in RAW_BIOMETRIC_FIELDS:
        assert raw_field not in data, f"PRIVACY LEAK DISCOVERED! Raw field '{raw_field}' found in /perimenopause-score!"
