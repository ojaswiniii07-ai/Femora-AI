"""Script to generate a multi-day biometric dataset and compute rolling 30-day z-scores."""

import os
import sys
from pathlib import Path
import pandas as pd

# Ensure root workspace directory is in python path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from app.ingestion.generator import generate_wearable_logs
from app.ingestion.parser import parse_records
from app.ingestion import store
from app.baseline.zscore import RollingZScoreEngine, compute_infradian_zscores


def main():
    print("=" * 70)
    print("   PROJECT FEMORA - DATA GENERATION & 30-DAY Z-SCORE COMPUTATION")
    print("=" * 70)

    # 1. Generate 90-day biometric dataset (~3 infradian cycles)
    csv_path = root_dir / "data" / "biometrics.csv"
    os.makedirs(csv_path.parent, exist_ok=True)

    print("\n[Step 1] Generating 90-day multi-cycle wearable biometric dataset...")
    df_raw = generate_wearable_logs(
        user_id="user_femora_01",
        num_days=90,
        output_path=str(csv_path),
        seed=123,
    )
    print(f" -> Successfully created multi-day dataset ({len(df_raw)} records) at: {csv_path}")

    # 2. Ingest into store
    print("\n[Step 2] Ingesting records into Femora store...")
    raw_records = df_raw.to_dict(orient="records")
    logs, errors = parse_records(raw_records)
    if errors:
        print(f" -> Encountered {len(errors)} parsing warnings!")

    store.clear_all()
    for log in logs:
        store.append_log(log)
    print(f" -> Ingested {len(logs)} records for user '{logs[0].user_id}'.")

    # 3. Compute rolling 30-day z-scores for every day
    print("\n[Step 3] Computing rolling 30-day z-scores across all signals...")
    engine = RollingZScoreEngine(window=30)
    metrics_baseline = engine.compute_all_metrics(user_id=logs[0].user_id, logs=logs)

    z_rows = []
    for idx, log in enumerate(logs):
        day_z = compute_infradian_zscores(user_id=log.user_id, log=log, history_logs=logs[:idx+1])
        row = {
            "user_id": log.user_id,
            "date": log.date,
            "hrv_rmssd_raw": log.hrv_rmssd,
            "hrv_rmssd_z": day_z.get("hrv_rmssd", {}).get("z_score"),
            "temp_trough_c_raw": log.temp_trough_c,
            "temp_trough_c_z": day_z.get("temp_trough_c", {}).get("z_score"),
            "sleep_hours_raw": log.sleep_hours,
            "sleep_hours_z": day_z.get("sleep_hours", {}).get("z_score"),
            "deep_sleep_pct_raw": log.deep_sleep_pct,
            "deep_sleep_pct_z": day_z.get("deep_sleep_pct", {}).get("z_score"),
            "speech_cadence_wpm_raw": log.speech_cadence_wpm,
            "speech_cadence_wpm_z": day_z.get("speech_cadence_wpm", {}).get("z_score"),
            "energy_level_raw": log.energy_level,
            "energy_level_z": day_z.get("energy_level", {}).get("z_score"),
        }
        z_rows.append(row)

    df_z = pd.DataFrame(z_rows)
    z_csv_path = root_dir / "data" / "biometrics_zscores.csv"
    df_z.to_csv(z_csv_path, index=False)
    print(f" -> Saved computed 30-day rolling z-scores dataset to: {z_csv_path}")

    # 4. Display sample summary output
    print("\n[Step 4] Sample Output (Days 25 to 35 - Rolling 30-day z-scores):")
    print("-" * 80)
    sample_df = df_z.iloc[24:35][["date", "hrv_rmssd_raw", "hrv_rmssd_z", "temp_trough_c_raw", "temp_trough_c_z"]]
    print(sample_df.to_string(index=False))

    print("\n" + "=" * 70)
    print("        COMPUTATION COMPLETE — DATASET & Z-SCORES PROCESSED")
    print("=" * 70)


if __name__ == "__main__":
    main()
