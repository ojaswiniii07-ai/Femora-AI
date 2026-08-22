"""
Random Forest Training Pipeline – MCPhases Dataset
====================================================
Model 1: Perimenopause Risk Predictor (binary)
Model 2: Cognitive Dynamic Load Scheduler (3-class)
"""

import os, warnings
import pandas as pd
import numpy as np
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score
from sklearn.metrics import (
    classification_report, confusion_matrix,
    roc_auc_score, ConfusionMatrixDisplay
)
from sklearn.preprocessing import label_binarize

warnings.filterwarnings("ignore")

# ────────────────────────────────────────────────────────────────────────────
# Paths
# ────────────────────────────────────────────────────────────────────────────
BASE   = os.path.dirname(os.path.abspath(__file__))
TRAIN  = os.path.join(BASE, "cleaned", "train")
TEST   = os.path.join(BASE, "cleaned", "test")
MODELS = os.path.join(BASE, "models")
os.makedirs(MODELS, exist_ok=True)

REPORT_PATH = os.path.join(MODELS, "evaluation_report.txt")
report_lines = []

def log(msg=""):
    print(msg)
    report_lines.append(msg)

# ────────────────────────────────────────────────────────────────────────────
# STEP 1 – Load & merge data
# ────────────────────────────────────────────────────────────────────────────
def load_and_merge(split="train"):
    d = TRAIN if split == "train" else TEST
    key = ["id", "study_interval", "day_in_study"]

    # Core: hormones + symptoms
    h = pd.read_csv(os.path.join(d, "hormones_and_selfreport.csv"))

    # Subject info → age
    s = pd.read_csv(os.path.join(d, "subject-info.csv"))[["id", "birth_year"]]
    s["age"] = 2022 - s["birth_year"]
    h = h.merge(s[["id", "age"]], on="id", how="left")

    # Sleep score (daily)
    sl = pd.read_csv(os.path.join(d, "sleep_score.csv"))
    sl_agg = sl.groupby(key)[
        ["overall_score", "composition_score", "revitalization_score",
         "duration_score", "deep_sleep_in_minutes", "restlessness"]
    ].mean().reset_index()
    sl_agg.columns = key + ["sl_" + c for c in
        ["overall_score","composition_score","revitalization_score",
         "duration_score","deep_sleep_in_minutes","restlessness"]]
    h = h.merge(sl_agg, on=key, how="left")

    # Resting heart rate (daily mean)
    rhr = pd.read_csv(os.path.join(d, "resting_heart_rate.csv"))
    rhr_agg = rhr.groupby(key)["value"].mean().reset_index().rename(
        columns={"value": "rhr_mean"})
    h = h.merge(rhr_agg, on=key, how="left")

    # HRV (daily mean)
    hrv = pd.read_csv(os.path.join(d, "heart_rate_variability_details.csv"))
    hrv_agg = hrv.groupby(key)[["rmssd","coverage","low_frequency","high_frequency"]].mean().reset_index()
    hrv_agg.columns = key + ["hrv_rmssd","hrv_coverage","hrv_lf","hrv_hf"]
    h = h.merge(hrv_agg, on=key, how="left")

    # Stress score (daily)
    st = pd.read_csv(os.path.join(d, "stress_score.csv"))
    stress_num_cols = ["stress_score","sleep_points","responsiveness_points","exertion_points"]
    stress_num_cols = [c for c in stress_num_cols if c in st.columns]
    st_agg = st.groupby(key)[stress_num_cols].mean().reset_index()
    st_agg.columns = key + ["st_" + c for c in stress_num_cols]
    h = h.merge(st_agg, on=key, how="left")

    # Active minutes (daily)
    am = pd.read_csv(os.path.join(d, "active_minutes.csv"))
    am_agg = am.groupby(key)[["sedentary","lightly","moderately","very"]].mean().reset_index()
    am_agg.columns = key + ["am_sedentary","am_lightly","am_moderately","am_very"]
    h = h.merge(am_agg, on=key, how="left")

    # Fill remaining NaN with column median
    num_cols = h.select_dtypes(include=[np.number]).columns
    h[num_cols] = h[num_cols].fillna(h[num_cols].median())

    return h

# ────────────────────────────────────────────────────────────────────────────
# STEP 2 – Engineer labels
# ────────────────────────────────────────────────────────────────────────────
def engineer_labels(df):
    phase_cols = [c for c in df.columns if c.startswith("phase_")]

    # ── Perimenopause Risk Score ────────────────────────────────────────────
    score = pd.Series(0, index=df.index)

    lh_75 = df["lh"].quantile(0.75)
    score += (df["lh"] > lh_75).astype(int) * 2

    # Estrogen variability per subject
    est_std = df.groupby("id")["estrogen"].transform("std")
    est_std_75 = est_std.quantile(0.75)
    score += (est_std > est_std_75).astype(int)

    # Low PDG in luteal phase
    is_luteal = df.get("phase_Luteal", pd.Series(0, index=df.index)) == 1
    pdg_25 = df["pdg"].quantile(0.25)
    score += (is_luteal & (df["pdg"] < pdg_25)).astype(int) * 2

    # Fatigue Very High
    if "fatigue_Very High" in df.columns:
        score += df["fatigue_Very High"].astype(int)

    # Sleep issues High or Very High
    for c in ["sleepissue_High", "sleepissue_Very High"]:
        if c in df.columns:
            score += df[c].astype(int)

    # Age ≥ 25
    score += (df["age"] >= 25).astype(int)

    df["perimenopause_risk"] = (score >= 3).astype(int)

    # ── Cognitive Load Score ────────────────────────────────────────────────
    cog = pd.Series(0, index=df.index)

    # Phase contribution
    if "phase_Menstrual"   in df.columns: cog -= df["phase_Menstrual"]   * 2
    if "phase_Luteal"      in df.columns: cog -= df["phase_Luteal"]      * 1
    if "phase_Follicular"  in df.columns: cog += df["phase_Follicular"]  * 0
    if "phase_Fertility"   in df.columns: cog += df["phase_Fertility"]   * 2

    # Sleep quality
    if "sl_overall_score" in df.columns:
        cog += (df["sl_overall_score"] > 0.5).astype(int)
        cog -= (df["sl_overall_score"] < -0.5).astype(int)

    # HRV (high rmssd = better autonomic recovery)
    if "hrv_rmssd" in df.columns:
        hrv_75 = df["hrv_rmssd"].quantile(0.75)
        cog += (df["hrv_rmssd"] > hrv_75).astype(int)

    # Self-reported stress (high stress → lower load capacity)
    for c in ["stress_High", "stress_Very High"]:
        if c in df.columns: cog -= df[c].astype(int) * 2
    for c in ["stress_Low", "stress_Very Low/Little"]:
        if c in df.columns: cog += df[c].astype(int)

    # Restlessness (high → poor sleep → lower load)
    if "sl_restlessness" in df.columns:
        rest_75 = df["sl_restlessness"].quantile(0.75)
        cog -= (df["sl_restlessness"] > rest_75).astype(int)

    # Map score to 3 classes
    df["cognitive_load"] = pd.cut(
        cog,
        bins=[-np.inf, -0.5, 1.5, np.inf],
        labels=[0, 1, 2]        # 0=Low, 1=Medium, 2=High
    ).astype(int)

    return df

# ────────────────────────────────────────────────────────────────────────────
# STEP 3 – Feature selection helpers
# ────────────────────────────────────────────────────────────────────────────
DROP_COLS = ["id", "study_interval", "day_in_study", "is_weekend",
             "perimenopause_risk", "cognitive_load",
             "birth_year"]           # derived into age already

def get_features(df, target):
    drop = DROP_COLS + [target]
    feat_cols = [c for c in df.select_dtypes(include=[np.number]).columns
                 if c not in drop]
    return df[feat_cols], df[target]

# ────────────────────────────────────────────────────────────────────────────
# STEP 4 – Train with GridSearchCV
# ────────────────────────────────────────────────────────────────────────────
PARAM_GRID = {
    "n_estimators"     : [100, 300],
    "max_depth"        : [None, 10, 20],
    "min_samples_split": [2, 5],
}

def train_model(X_train, y_train, model_name):
    log(f"\n{'─'*60}")
    log(f"  Training: {model_name}")
    log(f"  X_train shape: {X_train.shape}  |  classes: {sorted(y_train.unique())}")
    log(f"  Class distribution:\n{y_train.value_counts().to_string()}")

    rf = RandomForestClassifier(
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    gs = GridSearchCV(rf, PARAM_GRID, cv=cv, scoring="f1_weighted",
                      n_jobs=-1, verbose=1)
    gs.fit(X_train, y_train)

    log(f"  Best params  : {gs.best_params_}")
    log(f"  Best CV F1   : {gs.best_score_:.4f}")
    return gs.best_estimator_

# ────────────────────────────────────────────────────────────────────────────
# STEP 5 – Evaluate
# ────────────────────────────────────────────────────────────────────────────
def evaluate_model(model, X_test, y_test, model_name, label_names, tag):
    log(f"\n{'═'*60}")
    log(f"  EVALUATION: {model_name}")
    log(f"{'═'*60}")

    y_pred = model.predict(X_test)
    log("\n  Classification Report:")
    log(classification_report(y_test, y_pred, target_names=label_names))

    # ROC-AUC
    try:
        if len(label_names) == 2:
            y_prob = model.predict_proba(X_test)[:, 1]
            auc = roc_auc_score(y_test, y_prob)
        else:
            y_bin = label_binarize(y_test, classes=sorted(y_test.unique()))
            y_prob = model.predict_proba(X_test)
            auc = roc_auc_score(y_bin, y_prob, multi_class="ovr", average="weighted")
        log(f"  ROC-AUC (weighted OvR): {auc:.4f}")
    except Exception as e:
        log(f"  ROC-AUC: could not compute ({e})")

    # Cross-val on test
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(model, X_test, y_test, cv=cv,
                                scoring="f1_weighted", n_jobs=-1)
    log(f"  5-fold CV F1 (test set): {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    # Confusion matrix
    cm = confusion_matrix(y_test, y_pred)
    fig, ax = plt.subplots(figsize=(6, 5))
    disp = ConfusionMatrixDisplay(cm, display_labels=label_names)
    disp.plot(ax=ax, cmap="Blues", colorbar=False)
    ax.set_title(f"{model_name}\nConfusion Matrix", fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(MODELS, f"confusion_matrix_{tag}.png"), dpi=150)
    plt.close()

    # Feature importance
    fi = pd.DataFrame({
        "feature"   : X_test.columns,
        "importance": model.feature_importances_
    }).sort_values("importance", ascending=False)
    fi.to_csv(os.path.join(MODELS, f"feature_importance_{tag}.csv"), index=False)

    # Top-20 feature importance plot
    top20 = fi.head(20)
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(top20["feature"][::-1], top20["importance"][::-1], color="#4C72B0")
    ax.set_xlabel("Importance", fontsize=11)
    ax.set_title(f"{model_name}\nTop-20 Feature Importances", fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(MODELS, f"feature_importance_{tag}.png"), dpi=150)
    plt.close()

    log(f"\n  Top-10 features:")
    log(fi.head(10).to_string(index=False))

# ────────────────────────────────────────────────────────────────────────────
# MAIN
# ────────────────────────────────────────────────────────────────────────────
def main():
    log("=" * 60)
    log("  MCPhases – Random Forest Training Pipeline")
    log("=" * 60)

    # ── Load data ──────────────────────────────────────────────────────────
    log("\n[1/5] Loading & merging training data…")
    train_df = load_and_merge("train")
    log(f"  Merged train shape: {train_df.shape}")

    log("\n[2/5] Loading & merging test data…")
    test_df = load_and_merge("test")
    log(f"  Merged test shape : {test_df.shape}")

    # ── Engineer labels ────────────────────────────────────────────────────
    log("\n[3/5] Engineering labels…")
    train_df = engineer_labels(train_df)
    test_df  = engineer_labels(test_df)

    pm_dist  = train_df["perimenopause_risk"].value_counts()
    cog_dist = train_df["cognitive_load"].value_counts()
    log(f"  Perimenopause Risk dist (train):\n{pm_dist.to_string()}")
    log(f"  Cognitive Load dist (train):\n{cog_dist.to_string()}")

    # ────────────────────────────────────────────────────────────────────────
    # MODEL 1: Perimenopause Risk
    # ────────────────────────────────────────────────────────────────────────
    log("\n[4/5] Training Model 1 – Perimenopause Risk Predictor…")
    X_train_pm, y_train_pm = get_features(train_df, "perimenopause_risk")
    X_test_pm,  y_test_pm  = get_features(test_df,  "perimenopause_risk")
    # Align columns (test may differ due to rare OHE categories)
    X_test_pm = X_test_pm.reindex(columns=X_train_pm.columns, fill_value=0)

    pm_model = train_model(X_train_pm, y_train_pm, "Perimenopause Risk RF")
    evaluate_model(pm_model, X_test_pm, y_test_pm,
                   "Perimenopause Risk Predictor",
                   label_names=["Low Risk", "High Risk"],
                   tag="perimenopause")
    joblib.dump(pm_model, os.path.join(MODELS, "perimenopause_rf_model.joblib"))
    log(f"\n  ✅ Saved → models/perimenopause_rf_model.joblib")

    # ────────────────────────────────────────────────────────────────────────
    # MODEL 2: Cognitive Dynamic Load
    # ────────────────────────────────────────────────────────────────────────
    log("\n[5/5] Training Model 2 – Cognitive Dynamic Load Scheduler…")
    X_train_cog, y_train_cog = get_features(train_df, "cognitive_load")
    X_test_cog,  y_test_cog  = get_features(test_df,  "cognitive_load")
    X_test_cog = X_test_cog.reindex(columns=X_train_cog.columns, fill_value=0)

    cog_model = train_model(X_train_cog, y_train_cog, "Cognitive Load RF")
    evaluate_model(cog_model, X_test_cog, y_test_cog,
                   "Cognitive Dynamic Load Scheduler",
                   label_names=["Low", "Medium", "High"],
                   tag="cognitive_load")
    joblib.dump(cog_model, os.path.join(MODELS, "cognitive_load_rf_model.joblib"))
    log(f"\n  ✅ Saved → models/cognitive_load_rf_model.joblib")

    # ────────────────────────────────────────────────────────────────────────
    # Write report
    # ────────────────────────────────────────────────────────────────────────
    with open(REPORT_PATH, "w") as f:
        f.write("\n".join(report_lines))
    log(f"\n📄 Full report saved → {REPORT_PATH}")
    log("🎉 Training complete!")


if __name__ == "__main__":
    main()
