"""Unit & Integration Tests for Layer 1 — Data Ingestion."""

from datetime import date
import pytest
from app.ingestion.schemas import DailyLog, DailyLogIngest
from app.ingestion.parser import parse_record, parse_records, parse_csv
from app.ingestion.validator import validate_batch
from app.ingestion import store


@pytest.fixture(autouse=True)
def reset_store():
    """Ensure in-memory store is clean before each test."""
    store.clear_all()
    yield
    store.clear_all()


def test_daily_log_schema_validation():
    """Verify field constraints and defaults in DailyLog."""
    valid_raw = {
        "user_id": "test_user_1",
        "date": "2024-03-01",
        "energy_level": 7.5,
        "mood_score": 8.0,
        "sleep_hours": 7.2,
        "symptom_severity": 1.5,
    }
    log = parse_record(valid_raw)
    assert log.user_id == "test_user_1"
    assert log.date == date(2024, 3, 1)
    assert log.energy_level == 7.5
    assert log.flow_intensity is None
    assert log.is_period_start is False


def test_invalid_range_schema_validation():
    """Verify invalid numeric ranges trigger ValueError."""
    invalid_raw = {
        "user_id": "test_user_1",
        "date": "2024-03-01",
        "energy_level": 15.0,  # Max is 10.0
        "mood_score": 5.0,
        "sleep_hours": 8.0,
        "symptom_severity": 0.0,
    }
    with pytest.raises(ValueError):
        parse_record(invalid_raw)


def test_parse_csv_content():
    """Verify parsing CSV data into DailyLog records."""
    csv_data = """user_id,date,energy_level,mood_score,sleep_hours,symptom_severity,flow_intensity,is_period_start,notes
user_csv,2024-03-01,6.0,7.0,8.0,2.0,2,True,Start of cycle
user_csv,2024-03-02,5.5,6.5,7.5,3.0,3,False,Medium flow
"""
    logs, errors = parse_csv(csv_data)
    assert len(errors) == 0
    assert len(logs) == 2
    assert logs[0].user_id == "user_csv"
    assert logs[0].flow_intensity == 2
    assert logs[0].is_period_start is True


def test_store_upsert_and_retrieval():
    """Verify date-sorted storage and upsert semantics."""
    log1 = parse_record({
        "user_id": "user_store",
        "date": "2024-03-02",
        "energy_level": 5.0,
        "mood_score": 5.0,
        "sleep_hours": 7.0,
        "symptom_severity": 2.0,
    })
    log2 = parse_record({
        "user_id": "user_store",
        "date": "2024-03-01",
        "energy_level": 6.0,
        "mood_score": 6.0,
        "sleep_hours": 8.0,
        "symptom_severity": 1.0,
    })

    store.append_log(log1)
    store.append_log(log2)

    retrieved = store.get_user_logs("user_store")
    assert len(retrieved) == 2
    # Must be sorted by date (2024-03-01 first)
    assert retrieved[0].date == date(2024, 3, 1)
    assert retrieved[1].date == date(2024, 3, 2)
