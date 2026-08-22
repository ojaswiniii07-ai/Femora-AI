"""Project Femora - Baseline Verification Script.

Generates synthetic wearable logs (HRV, Sleep architecture, Temperature trough, Speech cadence),
saves to data/biometrics.csv, ingests into the baseline engine, and verifies
infradian z-score calculations (z = (x - mean_30) / std_30).
"""

import os
import sys
from pathlib import Path
import numpy as np

# Ensure root workspace directory is in python path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from app.ingestion.generator import generate_wearable_logs
from app.ingestion.parser import parse_records
from app.ingestion import store
from app.baseline.zscore import compute_infradian_zscores
from app.baseline.baseline_service import compute_baseline


def main():
    print("=" * 70)
    print("      PROJECT FEMORA - INFRADIAN BASELINE VERIFICATION SCRIPT")
    print("=" * 70)

    # 1. Generate synthetic wearable logs & save to data/biometrics.csv
    csv_path = root_dir / "data" / "biometrics.csv"
    os.makedirs(csv_path.parent, exist_ok=True)

    print(f"\n[Step 1] Generating 60 days of synthetic wearable logs...")
    df = generate_wearable_logs(
        user_id="user_femora_01",
        num_days=60,
        output_path=str(csv_path),
        seed=42,
    )
    print(f" -> Successfully saved {len(df)} records to: {csv_path}")

    # 2. Ingest into in-process store
    print("\n[Step 2] Ingesting logs into Femora store...")
    raw_records = df.to_dict(orient="records")
    logs, errors = parse_records(raw_records)
    if errors:
        print(f" -> Encountered {len(errors)} parsing errors!")
    for log in logs:
        store.append_log(log)
    print(f" -> Successfully ingested {len(logs)} daily log records for user '{logs[0].user_id}'.")

    # 3. Test compute_infradian_zscores on a sample day (Day 22 - Luteal phase)
    print("\n[Step 3] Testing compute_infradian_zscores() on Day 22 (Luteal phase thermal shift)...")
    sample_log = logs[21]  # Day 22 record
    user_id = sample_log.user_id

    z_scores = compute_infradian_zscores(user_id=user_id, log=sample_log)

    print(f"\nResults for {user_id} on {sample_log.date} (Cycle Day 22):")
    print(f"{'Metric':<22} | {'Raw Value':<10} | {'30d Mean':<10} | {'30d Std':<10} | {'z-Score':<10}")
    print("-" * 72)

    for metric, stats in z_scores.items():
        raw_val = f"{stats['raw']:.2f}"
        mean_val = f"{stats['mean_30']:.2f}" if stats['mean_30'] is not None else "N/A"
        std_val = f"{stats['std_30']:.2f}" if stats['std_30'] is not None else "N/A"
        z_val = f"{stats['z_score']:+.4f}" if stats['z_score'] is not None else "N/A"
        print(f"{metric:<22} | {raw_val:<10} | {mean_val:<10} | {std_val:<10} | {z_val:<10}")

    # 4. Verify mathematical calculation z = (x - mean) / std for temp_trough_c using raw history
    recent_22_logs = logs[:22]  # first 22 logs up to Day 22
    temp_vals = [float(l.temp_trough_c) for l in recent_22_logs if l.temp_trough_c is not None]
    
    raw = float(sample_log.temp_trough_c)
    unrounded_mean = float(np.mean(temp_vals))
    unrounded_std = float(np.std(temp_vals, ddof=1))
    calc_z = (raw - unrounded_mean) / unrounded_std

    temp_stats = z_scores["temp_trough_c"]

    print("\n[Step 4] Mathematical Formula Verification:")
    print(" Formula: z = (x - mean_30) / std_30")
    print(f" Raw Temperature (x)  : {raw:.2f} deg C")
    print(f" 30-day Mean (mean_30): {unrounded_mean:.4f} deg C")
    print(f" 30-day Std  (std_30) : {unrounded_std:.4f} deg C")
    print(f" Calculated z-Score   : {calc_z:+.4f}")
    print(f" Function z-Score     : {temp_stats['z_score']:+.4f}")

    assert temp_stats['z_score'] is not None, "z_score should not be None!"
    assert abs(calc_z - temp_stats['z_score']) < 1e-3, "z-score calculation mismatch!"
    print(" -> VERIFICATION SUCCESSFUL! z-score matches exact mathematical formula.")

    # 5. Full baseline service response verification
    print("\n[Step 5] Full Baseline & Cycle Phase Annotation Service Response:")
    full_resp = compute_baseline(user_id=user_id, as_of=sample_log.date)
    print(f" Inferred Cycle Phase : {full_resp.current_cycle.phase.upper()}")
    print(f" Cycle Day            : {full_resp.current_cycle.cycle_day}")
    print(f" Total Logs Used      : {full_resp.baseline.total_logs_used}")

    print("\n" + "=" * 70)
    print("                  INFRADIAN VERIFICATION COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
