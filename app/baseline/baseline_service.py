"""Layer 2 — Baseline orchestration service.

Wires together the z-score engine and cycle detector into a single
high-level API that the FastAPI router calls directly.
"""

from __future__ import annotations

import logging
from datetime import date
from typing import Optional

from app.ingestion import store
from app.baseline.zscore import RollingZScoreEngine
from app.baseline.cycle import estimate_cycle_phase, average_cycle_length
from app.baseline.models import BaselineResult, FullBaselineResponse

logger = logging.getLogger("femora.baseline.service")

_engine = RollingZScoreEngine(window=30)


def compute_baseline(user_id: str, as_of: Optional[date] = None) -> FullBaselineResponse:
    """Compute the full z-score baseline and current cycle phase for a user.

    Parameters
    ----------
    user_id:
        Target user identifier.
    as_of:
        Anchor date for cycle phase annotation (defaults to today).

    Returns
    -------
    FullBaselineResponse
        Combined baseline + cycle annotation ready for API serialization.

    Raises
    ------
    ValueError
        If no logs exist for the specified user.
    """
    logs = store.get_user_logs(user_id)
    logger.warning("DEBUG store modules: store=%s id=%s keys=%s logs_len=%d", store, id(store), store.get_all_user_ids(), len(logs))
    if not logs:
        raise ValueError(f"No logs found for user '{user_id}'. Ingest data first.")

    as_of = as_of or date.today()

    # ── Layer 2a: rolling z-scores ─────────────────────────────────────
    metrics = _engine.compute_all_metrics(user_id=user_id, logs=logs)

    baseline = BaselineResult(
        user_id=user_id,
        computed_at=as_of,
        window_days=30,
        metrics=metrics,
        total_logs_used=len(logs),
    )

    # ── Layer 2b: infradian cycle annotation ───────────────────────────
    cycle_annotation = estimate_cycle_phase(target_date=as_of, logs=logs)

    avg_len = average_cycle_length(logs)
    if avg_len:
        logger.info(
            "user=%s estimated avg cycle length=%.1f days", user_id, avg_len
        )

    logger.info(
        "Baseline computed for user=%s: %d metrics, %d log(s), phase=%s",
        user_id,
        len(metrics),
        len(logs),
        cycle_annotation.phase,
    )

    return FullBaselineResponse(
        user_id=user_id,
        baseline=baseline,
        current_cycle=cycle_annotation,
    )
