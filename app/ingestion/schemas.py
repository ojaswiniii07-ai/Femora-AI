"""Layer 1 — Canonical domain schemas and API-facing Pydantic models.

DailyLog is the single canonical record type that flows through the
entire Femora pipeline. All Layer 2 computations operate on lists of
DailyLog objects keyed by user_id.
"""

from __future__ import annotations

import datetime
import math
from typing import Optional, List, Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _clean_nan(v: Any) -> Any:
    """Helper to convert float('nan') or pd.NA to None."""
    if v is None or v == "":
        return None
    if isinstance(v, float) and math.isnan(v):
        return None
    return v


class DailyLog(BaseModel):
    """Canonical representation of one day's biometric and wearable log for a user."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "user_id": "user_001",
                "date": "2024-03-15",
                "energy_level": 6.5,
                "mood_score": 7.0,
                "sleep_hours": 7.5,
                "symptom_severity": 2.0,
                "hrv_rmssd": 58.4,
                "deep_sleep_pct": 21.5,
                "rem_sleep_pct": 23.0,
                "temp_trough_c": 36.42,
                "speech_cadence_wpm": 154.0,
                "flow_intensity": None,
                "is_period_start": False,
                "notes": "Felt energized during morning workout.",
            }
        }
    )

    user_id: str = Field(..., description="Unique user identifier")
    date: datetime.date = Field(..., description="Calendar date of the log entry")

    # ── Core self-reported biometric signals ───────────────────────────
    energy_level: Optional[float] = Field(
        default=5.0,
        ge=0.0,
        le=10.0,
        description="Self-reported energy level (0 = exhausted, 10 = peak)",
    )
    mood_score: Optional[float] = Field(
        default=5.0,
        ge=0.0,
        le=10.0,
        description="Composite mood rating (0 = very low, 10 = excellent)",
    )
    sleep_hours: Optional[float] = Field(
        default=7.0,
        ge=0.0,
        le=16.0,
        description="Total sleep duration in hours for the preceding night",
    )
    symptom_severity: Optional[float] = Field(
        default=0.0,
        ge=0.0,
        le=10.0,
        description="Aggregated symptom burden (0 = none, 10 = debilitating)",
    )

    # ── Wearable & passive biometric signals ───────────────────────────
    hrv_rmssd: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=300.0,
        description="Heart Rate Variability (RMSSD in ms)",
    )
    deep_sleep_pct: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=100.0,
        description="Deep sleep percentage of total sleep",
    )
    rem_sleep_pct: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=100.0,
        description="REM sleep percentage of total sleep",
    )
    temp_trough_c: Optional[float] = Field(
        default=None,
        ge=30.0,
        le=42.0,
        description="Nocturnal core body temperature trough in °C",
    )
    speech_cadence_wpm: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=400.0,
        description="Speech cadence / rate in words per minute",
    )

    # ── Cycle-specific signals ─────────────────────────────────────────
    flow_intensity: Optional[int] = Field(
        default=None,
        ge=0,
        le=4,
        description="Menstrual flow intensity (0=none, 1=light, 2=medium, 3=heavy, 4=very heavy). Null on non-bleeding days.",
    )
    is_period_start: bool = Field(
        default=False,
        description="True only on the first day of a new menstrual period",
    )

    # ── Optional annotations ───────────────────────────────────────────
    notes: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="Free-text qualitative notes",
    )

    @field_validator(
        "energy_level", "mood_score", "sleep_hours", "symptom_severity",
        "hrv_rmssd", "deep_sleep_pct", "rem_sleep_pct", "temp_trough_c",
        "speech_cadence_wpm", "flow_intensity", mode="before"
    )
    @classmethod
    def _coerce_nullable_fields(cls, v: object) -> Optional[Any]:
        cleaned = _clean_nan(v)
        if cleaned is None:
            return None
        return cleaned


# ── API-facing schemas ────────────────────────────────────────────────────────

class DailyLogIngest(DailyLog):
    """HTTP POST request body for ingesting a daily log entry."""
    pass


class IngestResponse(BaseModel):
    """Confirmation envelope returned after a successful ingest."""

    user_id: str
    date: datetime.date
    record_count: int = Field(description="Total logs stored for this user after this ingest")
    message: str = Field(default="Log ingested successfully")


class UserLogsResponse(BaseModel):
    """Response envelope containing all stored logs for a user."""

    user_id: str
    record_count: int
    logs: List[DailyLog]
