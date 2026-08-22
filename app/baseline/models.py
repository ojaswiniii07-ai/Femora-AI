"""Layer 2 — Baseline and cycle API response schemas."""

from __future__ import annotations

from datetime import date
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field


# ── Z-score schemas ────────────────────────────────────────────────────────────

class ZScorePoint(BaseModel):
    """A single z-score data point on a specific date."""

    date: date
    raw_value: float = Field(description="Original observed metric value")
    window_mean: Optional[float] = Field(
        default=None,
        description="Rolling 30-day sample mean (μ₃₀) used for this observation",
    )
    window_std: Optional[float] = Field(
        default=None,
        description="Rolling 30-day sample std-dev (σ₃₀) used for this observation",
    )
    z_score: Optional[float] = Field(
        default=None,
        description=(
            "Standardised score z = (x - μ₃₀) / σ₃₀. "
            "Null when fewer than 2 observations exist in the window, "
            "or when σ₃₀ = 0 (constant signal)."
        ),
    )
    window_size: int = Field(description="Actual number of observations in the rolling window")


class MetricBaseline(BaseModel):
    """Rolling z-score time series for one metric."""

    metric: str = Field(description="Metric name, e.g. 'energy_level'")
    points: List[ZScorePoint]
    latest_z: Optional[float] = Field(
        default=None,
        description="Most recent z-score (last point in the series)",
    )
    latest_interpretation: Optional[str] = Field(
        default=None,
        description=(
            "Human-readable interpretation of the latest z-score. "
            "E.g. 'within normal range', 'moderately elevated', 'critically low'."
        ),
    )


class BaselineResult(BaseModel):
    """Complete rolling z-score baseline for all metrics of a user."""

    user_id: str
    computed_at: date
    window_days: int = Field(default=30, description="Rolling window length in calendar days")
    metrics: Dict[str, MetricBaseline]
    total_logs_used: int


# ── Infradian cycle schemas ────────────────────────────────────────────────────

CyclePhase = Literal["menstrual", "follicular", "ovulatory", "luteal", "unknown"]


class CyclePhaseAnnotation(BaseModel):
    """Annotates a date with its inferred infradian cycle phase and day."""

    date: date
    cycle_day: Optional[int] = Field(
        default=None,
        description="Day within the current cycle (1-indexed from last period start). Null if no period start marker found.",
    )
    phase: CyclePhase = Field(
        description="Inferred cycle phase based on cycle_day mapping",
    )
    days_since_last_period: Optional[int] = Field(
        default=None,
        description="Calendar days elapsed since last is_period_start=True log",
    )


class FullBaselineResponse(BaseModel):
    """Complete API response for GET /api/v1/users/{user_id}/baseline."""

    user_id: str
    baseline: BaselineResult
    current_cycle: Optional[CyclePhaseAnnotation] = Field(
        default=None,
        description="Cycle phase annotation for today (or the most recent log date)",
    )
