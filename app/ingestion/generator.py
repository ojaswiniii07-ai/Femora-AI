"""Synthetic Data Generator for Wearable & Infradian Biometrics.

Generates realistic 60-day time-series logs capturing the ~28-day infradian cycle:
- HRV RMSSD (ms)
- Sleep Architecture (Deep Sleep %, REM Sleep %)
- Nocturnal Core Body Temperature Trough (°C)
- Speech Cadence (Words Per Minute)
- Self-reported energy, mood, symptom severity, and menstrual flow
"""

from datetime import date, timedelta
from typing import List, Optional
import math
import numpy as np
import pandas as pd

from app.ingestion.schemas import DailyLog


def generate_wearable_logs(
    user_id: str = "user_femora_01",
    num_days: int = 60,
    start_date: Optional[date] = None,
    output_path: Optional[str] = "data/biometrics.csv",
    seed: int = 42,
) -> pd.DataFrame:
    """Generate synthetic wearable and biometric logs over an infradian cycle.

    Parameters
    ----------
    user_id:
        User identifier.
    num_days:
        Number of daily logs to generate (default 60 days).
    start_date:
        Starting date (defaults to 2024-01-01 if None).
    output_path:
        File path to save the generated CSV. If None, CSV export is skipped.
    seed:
        Random seed for reproducible noise generation.

    Returns
    -------
    pd.DataFrame
        DataFrame containing all generated synthetic daily records.
    """
    rng = np.random.default_rng(seed)
    start = start_date or date(2024, 1, 1)

    records: List[dict] = []

    for i in range(num_days):
        current_date = start + timedelta(days=i)
        cycle_day = (i % 28) + 1  # 1 to 28 day cycle

        # Period start occurs on Day 1 and Day 29
        is_period_start = (cycle_day == 1)

        # Flow intensity during days 1 to 4
        if cycle_day in (1, 2):
            flow_intensity = int(rng.choice([3, 4]))
        elif cycle_day in (3, 4):
            flow_intensity = int(rng.choice([1, 2]))
        else:
            flow_intensity = None

        # ── Infradian cycle physiological dynamics ──────────────────────
        # 1. Nocturnal Body Temperature Trough (classic thermal shift: +0.4°C in luteal)
        if cycle_day <= 13:
            # Follicular phase: lower temp ~36.38°C
            base_temp = 36.38 + rng.normal(0, 0.08)
        elif cycle_day in (14, 15):
            # Ovulatory dip & transition
            base_temp = 36.25 + rng.normal(0, 0.05)
        else:
            # Luteal phase: elevated temp ~36.85°C (progesterone effect)
            base_temp = 36.85 + rng.normal(0, 0.09)

        # 2. HRV (RMSSD ms) — higher in follicular/ovulatory, lower in luteal
        if cycle_day <= 16:
            base_hrv = 68.0 + 10.0 * math.sin((cycle_day / 16.0) * math.pi) + rng.normal(0, 3.5)
        else:
            base_hrv = 42.0 + rng.normal(0, 3.0)  # Sympathetic elevation in luteal

        # 3. Sleep Architecture
        deep_sleep = 21.0 + 3.0 * math.cos((cycle_day / 28.0) * 2 * math.pi) + rng.normal(0, 1.2)
        rem_sleep = 23.5 + 2.5 * math.sin((cycle_day / 28.0) * 2 * math.pi) + rng.normal(0, 1.5)
        total_sleep = 7.5 + rng.normal(0, 0.4)

        # 4. Speech Cadence (Words Per Minute) — active/fast near ovulation
        speech_cadence = 152.0 + 12.0 * math.exp(-((cycle_day - 14) ** 2) / 10.0) + rng.normal(0, 2.5)

        # 5. Energy, Mood & Symptoms
        if cycle_day <= 5:
            energy = 4.5 + rng.normal(0, 0.5)
            mood = 5.2 + rng.normal(0, 0.5)
            symptoms = 5.5 + rng.normal(0, 0.8)
        elif cycle_day <= 16:
            energy = 7.8 + rng.normal(0, 0.4)
            mood = 8.0 + rng.normal(0, 0.4)
            symptoms = 0.5 + rng.normal(0, 0.3)
        else:
            energy = 5.8 + rng.normal(0, 0.5)
            mood = 6.0 + rng.normal(0, 0.5)
            symptoms = 3.2 + rng.normal(0, 0.6)

        record = {
            "user_id": user_id,
            "date": current_date.isoformat(),
            "energy_level": round(float(np.clip(energy, 0, 10)), 2),
            "mood_score": round(float(np.clip(mood, 0, 10)), 2),
            "sleep_hours": round(float(np.clip(total_sleep, 4, 12)), 2),
            "symptom_severity": round(float(np.clip(symptoms, 0, 10)), 2),
            "hrv_rmssd": round(float(np.clip(base_hrv, 10, 150)), 2),
            "deep_sleep_pct": round(float(np.clip(deep_sleep, 5, 40)), 2),
            "rem_sleep_pct": round(float(np.clip(rem_sleep, 5, 40)), 2),
            "temp_trough_c": round(float(np.clip(base_temp, 35.5, 38.5)), 2),
            "speech_cadence_wpm": round(float(np.clip(speech_cadence, 80, 250)), 2),
            "flow_intensity": flow_intensity,
            "is_period_start": is_period_start,
            "notes": f"Synthetic infradian log day {cycle_day}",
        }
        records.append(record)

    df = pd.DataFrame(records)

    if output_path:
        df.to_csv(output_path, index=False)

    return df
