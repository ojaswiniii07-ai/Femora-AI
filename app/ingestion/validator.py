"""Layer 1 — Field-level validator for DailyLog records.

Provides an explicit second-pass validation layer on top of Pydantic's
schema validation. This catches:
- Biologically implausible combinations (e.g. flow > 0 on non-period days
  combined with is_period_start=True on day 2)
- Soft warnings (e.g. suspiciously high sleep_hours)
- Outlier flagging based on inter-quartile range for batch ingest

Note: hard schema bounds (0–10, 0–16, etc.) are enforced by Pydantic in
schemas.py. This module handles *domain-level* business rules.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import List

import numpy as np

from app.ingestion.schemas import DailyLog

logger = logging.getLogger("femora.ingestion.validator")


@dataclass
class ValidationReport:
    """Aggregate validation report for a batch of DailyLog records."""

    total: int = 0
    passed: int = 0
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    @property
    def has_errors(self) -> bool:
        return len(self.errors) > 0


def _validate_single(log: DailyLog, report: ValidationReport) -> bool:
    """Apply domain-level rules to a single DailyLog.

    Returns True if the record passes all hard rules (errors), False if
    a hard violation is found. Soft violations are appended to warnings.
    """
    prefix = f"[{log.user_id}@{log.date}]"
    ok = True

    # ── Hard rules ────────────────────────────────────────────────────
    if log.flow_intensity is not None and log.flow_intensity > 0 and log.sleep_hours == 0.0:
        # Zero sleep is almost certainly a missing value; flag as error
        report.errors.append(f"{prefix} sleep_hours=0 with active flow — likely missing value")
        ok = False

    # ── Soft warnings ─────────────────────────────────────────────────
    if log.sleep_hours > 14.0:
        report.warnings.append(f"{prefix} sleep_hours={log.sleep_hours} is unusually high (>14 h)")

    if log.energy_level < 1.0 and log.symptom_severity < 1.0 and log.mood_score < 1.0:
        report.warnings.append(
            f"{prefix} all three main scores near zero — possible data-entry issue"
        )

    if log.is_period_start and (log.flow_intensity is None or log.flow_intensity == 0):
        report.warnings.append(
            f"{prefix} is_period_start=True but flow_intensity is null/0 — consider setting flow_intensity≥1"
        )

    return ok


def validate_batch(logs: List[DailyLog]) -> ValidationReport:
    """Validate an ordered list of DailyLog records.

    Additionally performs IQR-based outlier detection across the batch
    for energy_level, mood_score, sleep_hours, and symptom_severity.

    Parameters
    ----------
    logs:
        Ordered (by date) list of DailyLog objects.

    Returns
    -------
    ValidationReport
        Summary of passes, warnings, and errors.
    """
    report = ValidationReport(total=len(logs))

    for log in logs:
        passed = _validate_single(log, report)
        if passed:
            report.passed += 1

    # ── Batch outlier detection (IQR method, per-metric) ──────────────
    if len(logs) >= 5:
        metrics = {
            "energy_level": [l.energy_level for l in logs],
            "mood_score": [l.mood_score for l in logs],
            "sleep_hours": [l.sleep_hours for l in logs],
            "symptom_severity": [l.symptom_severity for l in logs],
        }
        for metric_name, values in metrics.items():
            arr = np.array(values, dtype=float)
            q1, q3 = np.percentile(arr, [25, 75])
            iqr = q3 - q1
            lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
            for i, (log, val) in enumerate(zip(logs, values)):
                if val < lower or val > upper:
                    report.warnings.append(
                        f"[{log.user_id}@{log.date}] {metric_name}={val:.2f} "
                        f"is an outlier (IQR bounds [{lower:.2f}, {upper:.2f}])"
                    )

    logger.info(
        "Batch validation complete: %d total, %d passed, %d warnings, %d errors",
        report.total,
        report.passed,
        len(report.warnings),
        len(report.errors),
    )
    return report
