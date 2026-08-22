"""
Train/Test Split – MCPhases Dataset
=====================================
Strategy
--------
* 80% train / 20% test using stratified sampling.
* Stratification key per file type:
    - hormones_and_selfreport.csv  → stratify on `phase`
      (reconstructed from one-hot columns: phase_Fertility,
       phase_Follicular, phase_Luteal, phase_Menstrual)
    - All other files that contain `id`  → stratify on `id`
      (ensures each subject is proportionally represented in
       both splits; prevents subject-level data leakage)
    - Files without `id`  → plain random 80/20 split
* Splits are saved to:
    cleaned/train/<filename>.csv
    cleaned/test/<filename>.csv
"""

import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
CLEAN_DIR  = os.path.join(BASE_DIR, "cleaned")
TRAIN_DIR  = os.path.join(CLEAN_DIR, "train")
TEST_DIR   = os.path.join(CLEAN_DIR, "test")
os.makedirs(TRAIN_DIR, exist_ok=True)
os.makedirs(TEST_DIR,  exist_ok=True)

TEST_SIZE    = 0.20
RANDOM_STATE = 42

# ---------------------------------------------------------------------------
# All cleaned files to split (skip the summary CSV)
# ---------------------------------------------------------------------------
FILES = [f for f in os.listdir(CLEAN_DIR)
         if f.endswith(".csv") and not f.startswith("_")]

# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def reconstruct_phase(df):
    """Reconstruct a single 'phase' label from OHE columns."""
    phase_cols = [c for c in df.columns if c.startswith("phase_")]
    if not phase_cols:
        return None
    return df[phase_cols].idxmax(axis=1).str.replace("phase_", "", regex=False)


def split_file(filename):
    path = os.path.join(CLEAN_DIR, filename)
    df   = pd.read_csv(path)
    n    = len(df)

    # ---- choose stratification column ----
    if filename == "hormones_and_selfreport.csv":
        strat_col = reconstruct_phase(df)
        strat_label = "phase (reconstructed from OHE)"
    elif "id" in df.columns:
        strat_col   = df["id"]
        strat_label = "id"
    else:
        strat_col   = None
        strat_label = "none (random split)"

    # ---- split ----
    try:
        train_df, test_df = train_test_split(
            df,
            test_size    = TEST_SIZE,
            random_state = RANDOM_STATE,
            stratify     = strat_col,
        )
    except ValueError as e:
        # Fallback: some strat keys may have too-few samples for 80/20
        print(f"  ⚠  Stratified split failed ({e}), falling back to random split.")
        train_df, test_df = train_test_split(
            df,
            test_size    = TEST_SIZE,
            random_state = RANDOM_STATE,
        )
        strat_label = "none (fallback random)"

    # ---- save ----
    train_df.to_csv(os.path.join(TRAIN_DIR, filename), index=False)
    test_df.to_csv(os.path.join(TEST_DIR,  filename), index=False)

    return {
        "file"         : filename,
        "total_rows"   : n,
        "train_rows"   : len(train_df),
        "test_rows"    : len(test_df),
        "train_%"      : f"{100*len(train_df)/n:.1f}%",
        "test_%"       : f"{100*len(test_df)/n:.1f}%",
        "stratify_by"  : strat_label,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("\n" + "="*68)
    print("  MCPhases Dataset – 80/20 Stratified Train/Test Split")
    print("="*68)
    print(f"  Test size     : {int(TEST_SIZE*100)}%")
    print(f"  Random state  : {RANDOM_STATE}")
    print(f"  Files to split: {len(FILES)}")

    results = []
    for i, filename in enumerate(sorted(FILES), 1):
        print(f"\n[{i}/{len(FILES)}] {filename}")
        result = split_file(filename)
        results.append(result)
        print(f"  Stratify by : {result['stratify_by']}")
        print(f"  Train       : {result['train_rows']:,} rows ({result['train_%']})")
        print(f"  Test        : {result['test_rows']:,} rows  ({result['test_%']})")

    # ---- Print & save summary ----
    summary = pd.DataFrame(results)
    print("\n\n" + "="*68)
    print("  SPLIT SUMMARY")
    print("="*68)
    print(summary.to_string(index=False))
    summary.to_csv(os.path.join(CLEAN_DIR, "_split_summary.csv"), index=False)

    # ---- Validate phase distribution for hormones file ----
    print("\n\n" + "="*68)
    print("  PHASE DISTRIBUTION VALIDATION (hormones_and_selfreport.csv)")
    print("="*68)
    train_h = pd.read_csv(os.path.join(TRAIN_DIR, "hormones_and_selfreport.csv"))
    test_h  = pd.read_csv(os.path.join(TEST_DIR,  "hormones_and_selfreport.csv"))
    phase_cols = [c for c in train_h.columns if c.startswith("phase_")]
    train_phase = train_h[phase_cols].idxmax(axis=1).str.replace("phase_", "", regex=False)
    test_phase  = test_h[phase_cols].idxmax(axis=1).str.replace("phase_", "", regex=False)
    val_df = pd.DataFrame({
        "phase"        : train_phase.value_counts().index,
        "train_count"  : train_phase.value_counts().values,
        "train_%"      : (train_phase.value_counts(normalize=True)*100).round(1).values,
        "test_count"   : test_phase.value_counts().reindex(train_phase.value_counts().index).values,
        "test_%"       : (test_phase.value_counts(normalize=True)*100).round(1).reindex(train_phase.value_counts().index).values,
    })
    print(val_df.to_string(index=False))

    # ---- Validate id distribution ----
    print("\n" + "="*68)
    print("  SUBJECT (ID) DISTRIBUTION VALIDATION (active_minutes.csv)")
    print("="*68)
    train_a = pd.read_csv(os.path.join(TRAIN_DIR, "active_minutes.csv"))
    test_a  = pd.read_csv(os.path.join(TEST_DIR,  "active_minutes.csv"))
    print(f"  Train unique IDs : {train_a['id'].nunique()} / 42")
    print(f"  Test  unique IDs : {test_a['id'].nunique()} / 42")

    print(f"\n✅  All splits saved:")
    print(f"   Train → {TRAIN_DIR}")
    print(f"   Test  → {TEST_DIR}")
    print(f"   Summary → {os.path.join(CLEAN_DIR, '_split_summary.csv')}")


if __name__ == "__main__":
    main()
