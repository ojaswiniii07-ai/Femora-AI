"""Layer 2 — Rolling 30-day z-score engine.

Core formula
------------
For each observation x at position t in a time-ordered series:

    z_t = (x_t - μ_t) / σ_t

where:
    μ_t = sample mean of the W most-recent values up to and including t
    σ_t = sample std-dev (ddof=1) of the same W values
    W   = rolling window length (default 30 calendar days)

Edge cases
----------
* n < 2  → z is None  (undefined: need ≥ 2 points to compute a sample std)
* σ = 0  → z is None  (constant signal: all values identical → zero variance)
"""

from __future__ import annotations

import logging
from typing import Dict, List, Optional, Union

import numpy as np
import pandas as pd

from app.ingestion.schemas import DailyLog
from app.baseline.models import MetricBaseline, ZScorePoint

logger = logging.getLogger("femora.baseline.zscore")

# ── Constants ─────────────────────────────────────────────────────────────────

WINDOW: int = 30                    # Rolling window in number of observations
METRICS: List[str] = [
    "energy_level",
    "mood_score",
    "sleep_hours",
    "symptom_severity",
    "hrv_rmssd",
    "deep_sleep_pct",
    "rem_sleep_pct",
    "temp_trough_c",
    "speech_cadence_wpm",
]

_Z_INTERPRETATION_THRESHOLDS = [
    (2.0, "critically elevated"),
    (1.5, "moderately elevated"),
    (1.0, "mildly elevated"),
    (-1.0, "within normal range"),
    (-1.5, "mildly reduced"),
    (-2.0, "moderately reduced"),
    (float("-inf"), "critically reduced"),
]


def _interpret_z(z: Optional[float]) -> Optional[str]:
    """Map a z-score to a human-readable interpretation string."""
    if z is None:
        return "baseline building (insufficient data)"
    for threshold, label in _Z_INTERPRETATION_THRESHOLDS:
        if z >= threshold:
            return label
    return "critically reduced"


def _compute_metric_baseline(
    dates: List,
    values: List[Optional[float]],
    metric: str,
    window: int = WINDOW,
) -> MetricBaseline:
    """Compute rolling z-score for a single numeric metric.

    Filters out None/null values before computing rolling statistics.
    """
    valid_pairs = [(d, float(v)) for d, v in zip(dates, values) if v is not None]

    if not valid_pairs:
        return MetricBaseline(metric=metric, points=[], latest_z=None, latest_interpretation=_interpret_z(None))

    valid_dates, valid_values = zip(*valid_pairs)
    series = pd.Series(valid_values, index=pd.to_datetime(valid_dates), name=metric, dtype=float)

    rolling = series.rolling(window=window, min_periods=1)
    rolling_mean = rolling.mean()

    # Use min_periods=2 for std so we get NaN when n<2
    rolling_std = series.rolling(window=window, min_periods=2).std(ddof=1)
    rolling_count = rolling.count()

    # z = (x - mu) / sigma
    with np.errstate(invalid="ignore", divide="ignore"):
        raw_z = (series - rolling_mean) / rolling_std

    raw_z = raw_z.replace([np.inf, -np.inf], np.nan)

    points: List[ZScorePoint] = []
    for dt, raw_val, mu, sigma, z_val, n in zip(
        series.index, series.values, rolling_mean.values,
        rolling_std.values, raw_z.values, rolling_count.values,
    ):
        z_clean: Optional[float] = None if (np.isnan(z_val) if isinstance(z_val, float) else False) else float(z_val)
        mu_clean: Optional[float] = None if np.isnan(mu) else round(float(mu), 4)
        sigma_clean: Optional[float] = None if np.isnan(sigma) else round(float(sigma), 4)

        points.append(
            ZScorePoint(
                date=dt.date(),
                raw_value=round(float(raw_val), 4),
                window_mean=mu_clean,
                window_std=sigma_clean,
                z_score=round(z_clean, 4) if z_clean is not None else None,
                window_size=int(n),
            )
        )

    latest_point = points[-1] if points else None
    latest_z = latest_point.z_score if latest_point else None

    return MetricBaseline(
        metric=metric,
        points=points,
        latest_z=latest_z,
        latest_interpretation=_interpret_z(latest_z),
    )


class RollingZScoreEngine:
    """Engine that computes rolling z-scores across all biometric and wearable metrics."""

    def __init__(self, window: int = WINDOW) -> None:
        self.window = window

    def compute_all_metrics(
        self,
        user_id: str,
        logs: List[DailyLog],
    ) -> Dict[str, MetricBaseline]:
        """Compute rolling z-score baselines for all available metrics."""
        if not logs:
            logger.warning("No logs available for user=%s; returning empty baseline.", user_id)
            return {}

        dates = [log.date for log in logs]
        result: Dict[str, MetricBaseline] = {}

        for metric in METRICS:
            values = [getattr(log, metric, None) for log in logs]
            result[metric] = _compute_metric_baseline(
                dates=dates,
                values=values,
                metric=metric,
                window=self.window,
            )

        # Flow intensity
        flow_values = [log.flow_intensity for log in logs]
        if any(v is not None for v in flow_values):
            result["flow_intensity"] = _compute_metric_baseline(
                dates=dates,
                values=flow_values,
                metric="flow_intensity",
                window=self.window,
            )

        return result


def compute_infradian_zscores(
    user_id: str,
    log: Union[DailyLog, Dict],
    history_logs: Optional[List[DailyLog]] = None,
    window: int = WINDOW,
) -> Dict[str, Dict[str, Optional[float]]]:
    """Normalize incoming wearable/biometric signals against the user's 30-day baseline.

    Parameters
    ----------
    user_id:
        User identifier.
    log:
        Target DailyLog object or record dict representing incoming daily log.
    history_logs:
        Optional list of prior DailyLog objects for the user. If None, fetched from store.
    window:
        Rolling window length (default 30 days).

    Returns
    -------
    Dict[str, Dict[str, Optional[float]]]
        Dictionary mapping metric names to their calculated values:
        {
          "metric_name": {
             "raw": float,
             "mean_30": float | None,
             "std_30": float | None,
             "z_score": float | None,
          }
        }
    """
    if isinstance(log, dict):
        if "user_id" not in log:
            log["user_id"] = user_id
        target_log = DailyLog(**log)
    else:
        target_log = log

    if history_logs is None:
        from app.ingestion import store
        history_logs = store.get_user_logs(user_id)

    # Combine history + target log, filtering to relevant dates on or before target date
    all_logs_map = {l.date: l for l in history_logs if l.date <= target_log.date}
    all_logs_map[target_log.date] = target_log
    sorted_logs = sorted(all_logs_map.values(), key=lambda l: l.date)

    # Restrict to rolling window of up to `window` most recent logs
    recent_logs = sorted_logs[-window:]

    results: Dict[str, Dict[str, Optional[float]]] = {}

    for metric in METRICS:
        raw_val = getattr(target_log, metric, None)
        if raw_val is None:
            continue

        # Extract past values in window
        vals = [
            float(getattr(l, metric))
            for l in recent_logs
            if getattr(l, metric, None) is not None
        ]

        if len(vals) < 2:
            results[metric] = {
                "raw": float(raw_val),
                "mean_30": round(float(np.mean(vals)), 4) if vals else None,
                "std_30": None,
                "z_score": None,
            }
        else:
            mean_30 = float(np.mean(vals))
            std_30 = float(np.std(vals, ddof=1))
            if std_30 > 1e-8:
                z = (float(raw_val) - mean_30) / std_30
                z_clean = round(z, 4)
            else:
                z_clean = None

            results[metric] = {
                "raw": float(raw_val),
                "mean_30": round(mean_30, 4),
                "std_30": round(std_30, 4) if std_30 > 0 else 0.0,
                "z_score": z_clean,
            }

    return results
