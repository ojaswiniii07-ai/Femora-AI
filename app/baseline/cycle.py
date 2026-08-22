"""Layer 2 — Infradian cycle phase detection and annotation.

Infradian cycle model
---------------------
The ~28-day infradian (menstrual) cycle is divided into four canonical phases:

    Phase           Typical cycle days   Key characteristics
    ─────────────── ──────────────────── ──────────────────────────────────
    Menstrual       1–5                  Shedding; low estrogen & progesterone
    Follicular      6–13                 Rising estrogen; energy building
    Ovulatory       14–16                LH surge; peak energy & sociability
    Luteal          17–28                Rising then falling progesterone

Detection algorithm
-------------------
1. Find all log entries where is_period_start=True (user-reported).
2. For any target date, identify the most-recent period_start ≤ target date.
3. cycle_day = (target_date - period_start).days + 1
4. Map cycle_day to a phase using the table above.
5. If no period_start exists before the target date, phase = "unknown".

This is a *locally computed* heuristic — no external calendar or ML model
is required, satisfying the "Local AI Baseline" contract.
"""

from __future__ import annotations

import logging
from datetime import date, timedelta
from typing import List, Optional, Tuple

from app.ingestion.schemas import DailyLog
from app.baseline.models import CyclePhase, CyclePhaseAnnotation

logger = logging.getLogger("femora.baseline.cycle")

# ── Phase boundaries (cycle day ranges, inclusive) ────────────────────────────
# Ordered from latest to earliest for correct boundary detection.
_PHASE_MAP: List[Tuple[int, CyclePhase]] = [
    (17, "luteal"),       # days 17–28+  → luteal
    (14, "ovulatory"),    # days 14–16   → ovulatory
    (6,  "follicular"),   # days 6–13    → follicular
    (1,  "menstrual"),    # days 1–5     → menstrual
]


def _day_to_phase(cycle_day: int) -> CyclePhase:
    """Map an integer cycle day (1-indexed) to a cycle phase label.

    Uses a default cycle length of 28 days. Beyond day 28 the function
    folds back into luteal (extended luteal / late luteal phase) rather
    than erroring, since individual cycles vary between 21–35 days.
    """
    for start_day, phase in _PHASE_MAP:
        if cycle_day >= start_day:
            return phase
    return "unknown"


def extract_period_starts(logs: List[DailyLog]) -> List[date]:
    """Return a sorted list of dates where is_period_start=True."""
    return sorted(log.date for log in logs if log.is_period_start)


def estimate_cycle_phase(
    target_date: date,
    logs: List[DailyLog],
) -> CyclePhaseAnnotation:
    """Estimate the infradian cycle phase for a given target date.

    Parameters
    ----------
    target_date:
        The date for which the phase is estimated (usually today).
    logs:
        All available DailyLog records for the user (any order).

    Returns
    -------
    CyclePhaseAnnotation
        Cycle day, phase label, and days-since-last-period.
    """
    period_starts = extract_period_starts(logs)

    # Find the most-recent period start on or before target_date
    past_starts = [d for d in period_starts if d <= target_date]

    if not past_starts:
        logger.debug("No period start markers found on or before %s", target_date)
        return CyclePhaseAnnotation(
            date=target_date,
            cycle_day=None,
            phase="unknown",
            days_since_last_period=None,
        )

    last_period_start = max(past_starts)
    days_elapsed = (target_date - last_period_start).days  # 0-indexed gap
    cycle_day = days_elapsed + 1                           # 1-indexed cycle day

    phase = _day_to_phase(cycle_day)

    logger.debug(
        "target=%s last_period_start=%s cycle_day=%d phase=%s",
        target_date, last_period_start, cycle_day, phase,
    )

    return CyclePhaseAnnotation(
        date=target_date,
        cycle_day=cycle_day,
        phase=phase,
        days_since_last_period=days_elapsed,
    )


def annotate_log_sequence(logs: List[DailyLog]) -> List[CyclePhaseAnnotation]:
    """Annotate every log entry in the sequence with its cycle phase.

    Parameters
    ----------
    logs:
        Date-sorted list of DailyLog records (earliest first).

    Returns
    -------
    list[CyclePhaseAnnotation]
        One annotation per log entry, in the same order.
    """
    return [estimate_cycle_phase(log.date, logs) for log in logs]


def average_cycle_length(logs: List[DailyLog]) -> Optional[float]:
    """Estimate average cycle length in days from observed period starts.

    Requires at least 2 period-start markers to compute an interval.

    Returns
    -------
    float | None
        Mean inter-period interval in days, or None if insufficient data.
    """
    period_starts = extract_period_starts(logs)
    if len(period_starts) < 2:
        return None

    intervals = [
        (period_starts[i + 1] - period_starts[i]).days
        for i in range(len(period_starts) - 1)
    ]
    return sum(intervals) / len(intervals)
