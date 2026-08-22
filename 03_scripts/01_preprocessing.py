"""
Preprocessing Pipeline for MCPhases Dataset
============================================
Steps performed per file:
  1. Remove duplicate rows
  2. Fill missing numerical values with column median
  3. Fill missing categorical values with column mode
  4. One-hot encode categorical columns
  5. Standardize numerical columns (zero-mean, unit-variance)
  6. Save cleaned datasets to ./cleaned/ directory
"""

import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "cleaned")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# skip_ohe : columns NOT one-hot encoded (timestamps, free-text, JSON blobs)
# id_cols  : identifier columns not standardized
FILES = {
    # ---------- already processed (will be skipped if cleaned file exists) --
    "hormones_and_selfreport.csv": {
        "skip_ohe": [],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "subject-info.csv": {
        "skip_ohe": [],
        "id_cols": ["id", "birth_year", "age_of_first_menarche"],
    },
    "height_and_weight.csv": {
        "skip_ohe": [],
        "id_cols": ["id"],
    },
    "active_minutes.csv": {
        "skip_ohe": [],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "resting_heart_rate.csv": {
        "skip_ohe": [],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "sleep_score.csv": {
        "skip_ohe": ["timestamp"],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "stress_score.csv": {
        "skip_ohe": ["date", "timestamp"],
        "id_cols": ["id"],
    },
    "respiratory_rate_summary.csv": {
        "skip_ohe": ["timestamp"],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "demographic_vo2_max.csv": {
        "skip_ohe": [],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "computed_temperature.csv": {
        "skip_ohe": ["sleep_start_timestamp", "sleep_end_timestamp"],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "time_in_heart_rate_zones.csv": {
        "skip_ohe": [],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "active_zone_minutes.csv": {
        "skip_ohe": ["timestamp", "heart_zone_id"],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    # ---------- new files ---------------------------------------------------
    "altitude.csv": {
        "skip_ohe": ["timestamp"],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "calories.csv": {
        "skip_ohe": ["timestamp"],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "distance.csv": {
        "skip_ohe": ["timestamp"],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "estimated_oxygen_variation.csv": {
        "skip_ohe": ["timestamp"],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "exercise.csv": {
        # timestamps, JSON blobs and free-text fields are skipped from OHE
        "skip_ohe": [
            "start_timestamp", "last_modified_timestamp",
            "original_start_timestamp", "heartratezones",
            "activezoneminutes", "activitylevel",
        ],
        "id_cols": ["id", "study_interval", "start_day_in_study",
                    "last_modified_day_in_study", "original_start_day_in_study"],
    },
    "glucose.csv": {
        "skip_ohe": ["timestamp"],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "heart_rate.csv": {
        "skip_ohe": ["timestamp"],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "heart_rate_variability_details.csv": {
        "skip_ohe": ["timestamp"],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "sleep.csv": {
        "skip_ohe": [
            "sleep_start_timestamp", "sleep_end_timestamp", "levels",
        ],
        "id_cols": ["id", "study_interval",
                    "sleep_start_day_in_study", "sleep_end_day_in_study"],
    },
    "steps.csv": {
        "skip_ohe": ["timestamp"],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
    "wrist_temperature.csv": {
        "skip_ohe": ["timestamp"],
        "id_cols": ["id", "study_interval", "day_in_study"],
    },
}

# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def remove_duplicates(df):
    before = len(df)
    df = df.drop_duplicates()
    return df, before - len(df)


def fill_missing_numerical(df):
    details = []
    for col in df.select_dtypes(include=[np.number]).columns:
        n = df[col].isna().sum()
        if n > 0:
            med = df[col].median()
            df[col] = df[col].fillna(med)
            details.append(f"    '{col}': {n:,} NaN → median={med:.4g}")
    return df, details


def fill_missing_categorical(df):
    details = []
    for col in df.select_dtypes(include=["object", "bool"]).columns:
        n = df[col].isna().sum()
        if n > 0:
            mode_val = df[col].mode()[0]
            df[col] = df[col].fillna(mode_val)
            details.append(f"    '{col}': {n:,} NaN → mode='{mode_val}'")
    return df, details


def one_hot_encode(df, skip):
    cat_cols = [c for c in df.select_dtypes(include=["object"]).columns if c not in skip]
    if cat_cols:
        df = pd.get_dummies(df, columns=cat_cols, drop_first=False, dtype=int)
    return df, cat_cols


def standardize_numerical(df, skip):
    candidate = [c for c in df.select_dtypes(include=[np.number]).columns if c not in skip]
    # Skip binary OHE columns (only contain 0/1)
    ohe_bin = [c for c in candidate if set(df[c].dropna().unique()).issubset({0, 1})]
    num_cols = [c for c in candidate if c not in ohe_bin]
    if num_cols:
        scaler = StandardScaler()
        df[num_cols] = scaler.fit_transform(df[num_cols])
    return df, num_cols


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------

def preprocess_file(filename, config, force=False):
    filepath = os.path.join(BASE_DIR, filename)
    out_path  = os.path.join(OUTPUT_DIR, filename)

    if not os.path.exists(filepath):
        print(f"  ⚠  Not found, skipping: {filename}")
        return None

    if os.path.exists(out_path) and not force:
        print(f"  ↩  Already cleaned, skipping: {filename}")
        df_out = pd.read_csv(out_path, nrows=0)  # just get shape cheaply
        df_full = pd.read_csv(out_path)
        return {
            "file": filename,
            "original_rows": "—",
            "cleaned_rows": len(df_full),
            "cleaned_cols": len(df_full.columns),
            "duplicates_removed": "—",
            "num_cols_imputed": "—",
            "cat_cols_imputed": "—",
            "ohe_source_cols": "—",
            "scaled_cols": "—",
            "status": "skipped (already done)",
        }

    print(f"\n{'='*62}")
    print(f"  Processing: {filename}")
    print(f"{'='*62}")

    df = pd.read_csv(filepath)
    orig_shape = df.shape
    print(f"  Original shape : {orig_shape}")

    df, n_dups = remove_duplicates(df)
    print(f"  Step 1 – Duplicates removed   : {n_dups:,}")

    df, num_details = fill_missing_numerical(df)
    print(f"  Step 2 – Numerical NaN filled  : {len(num_details)} column(s)")
    for d in num_details: print(d)

    df, cat_details = fill_missing_categorical(df)
    print(f"  Step 3 – Categorical NaN filled: {len(cat_details)} column(s)")
    for d in cat_details: print(d)

    df, ohe_cols = one_hot_encode(df, skip=config.get("skip_ohe", []))
    print(f"  Step 4 – OHE columns           : {ohe_cols if ohe_cols else 'none'}")

    skip_scale = list(set(config.get("id_cols", [])))
    df, scaled_cols = standardize_numerical(df, skip=skip_scale)
    print(f"  Step 5 – Standardized columns  : {len(scaled_cols)}")

    df.to_csv(out_path, index=False)
    print(f"  Saved → {out_path}")
    print(f"  Final shape    : {df.shape}")

    return {
        "file": filename,
        "original_rows": orig_shape[0],
        "cleaned_rows": df.shape[0],
        "cleaned_cols": df.shape[1],
        "duplicates_removed": n_dups,
        "num_cols_imputed": len(num_details),
        "cat_cols_imputed": len(cat_details),
        "ohe_source_cols": len(ohe_cols),
        "scaled_cols": len(scaled_cols),
        "status": "done",
    }


def main():
    print("\n" + "="*62)
    print("  MCPhases Dataset – Full Preprocessing Pipeline")
    print("="*62)
    print(f"  Total files to process: {len(FILES)}")

    rows = []
    for i, (filename, config) in enumerate(FILES.items(), 1):
        print(f"\n[{i}/{len(FILES)}]", end="")
        result = preprocess_file(filename, config)
        if result:
            rows.append(result)

    print("\n\n" + "="*62)
    print("  FULL PREPROCESSING SUMMARY")
    print("="*62)
    summary = pd.DataFrame(rows)
    print(summary.to_string(index=False))
    summary.to_csv(os.path.join(OUTPUT_DIR, "_preprocessing_summary.csv"), index=False)
    print(f"\n✅  All done! Cleaned files saved to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
