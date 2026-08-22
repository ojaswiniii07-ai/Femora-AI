"""
Femora AI — Model Improvements Pipeline
=========================================
Implements all P0–P3 improvements:
  P0: LOSO cross-validation, SHAP explainability
  P1: Temporal features, SMOTE, PR-AUC, calibration, significance tests
  P2: Wrist temp + glucose features, Optuna, ensemble stacking
  P3: Fairness audit across age groups
"""

import os, warnings, time
import pandas as pd
import numpy as np
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns

from sklearn.linear_model    import LogisticRegression
from sklearn.ensemble        import RandomForestClassifier
from sklearn.model_selection import (
    LeaveOneGroupOut, StratifiedKFold, cross_val_predict, cross_val_score
)
from sklearn.metrics import (
    classification_report, confusion_matrix, f1_score, accuracy_score,
    roc_auc_score, precision_recall_curve, average_precision_score,
    ConfusionMatrixDisplay
)
from sklearn.preprocessing  import label_binarize
from sklearn.pipeline       import Pipeline
from sklearn.impute          import SimpleImputer
from sklearn.calibration    import CalibratedClassifierCV, calibration_curve
from scipy.stats            import ttest_rel

from xgboost  import XGBClassifier
from lightgbm import LGBMClassifier
import shap
import optuna
from imblearn.over_sampling import SMOTE
from imblearn.pipeline      import Pipeline as ImbPipeline

optuna.logging.set_verbosity(optuna.logging.WARNING)
warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────────────────────────────────────
# Paths
# ─────────────────────────────────────────────────────────────────────────────
BASE   = os.path.dirname(os.path.abspath(__file__))
CLEAN  = os.path.join(BASE, "cleaned")
MODELS = os.path.join(BASE, "models")
OUTDIR = os.path.join(BASE, "outputs", "improvements")
os.makedirs(OUTDIR, exist_ok=True)

KEY = ["id", "study_interval", "day_in_study"]

report = []
def log(msg=""):
    print(msg)
    report.append(msg)

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 1: DATA LOADING + TEMPORAL FEATURE ENGINEERING (P1)
# ═══════════════════════════════════════════════════════════════════════════
def load_all_data():
    """Load and merge all available data sources including previously unused ones."""
    log("\n" + "="*64)
    log("  SECTION 1: DATA LOADING + FEATURE ENGINEERING")
    log("="*64)

    h = pd.read_csv(os.path.join(BASE, "hormones_and_selfreport.csv"))
    s = pd.read_csv(os.path.join(BASE, "subject-info.csv"))
    s["age"] = 2022 - s["birth_year"]
    h = h.merge(s[["id","age"]], on="id", how="left")

    # ── Sleep ──────────────────────────────────────────────────────────────
    sl = pd.read_csv(os.path.join(BASE, "sleep_score.csv"))
    sl_agg = sl.groupby(KEY)[
        ["overall_score","composition_score","revitalization_score",
         "duration_score","deep_sleep_in_minutes","restlessness"]
    ].mean().reset_index()
    sl_agg.columns = KEY + ["sl_"+c for c in
        ["overall_score","composition_score","revitalization_score",
         "duration_score","deep_sleep_in_minutes","restlessness"]]
    h = h.merge(sl_agg, on=KEY, how="left")

    # ── Resting Heart Rate ──────────────────────────────────────────────────
    rhr = pd.read_csv(os.path.join(BASE, "resting_heart_rate.csv"))
    rhr_a = rhr.groupby(KEY)["value"].mean().reset_index().rename(columns={"value":"rhr_mean"})
    h = h.merge(rhr_a, on=KEY, how="left")

    # ── HRV ──────────────────────────────────────────────────────────────
    hrv = pd.read_csv(os.path.join(BASE, "heart_rate_variability_details.csv"))
    hrv_a = hrv.groupby(KEY)[["rmssd","coverage","low_frequency","high_frequency"]].mean().reset_index()
    hrv_a.columns = KEY + ["hrv_rmssd","hrv_coverage","hrv_lf","hrv_hf"]
    h = h.merge(hrv_a, on=KEY, how="left")

    # ── Stress ──────────────────────────────────────────────────────────────
    st = pd.read_csv(os.path.join(BASE, "stress_score.csv"))
    st_num = [c for c in ["stress_score","sleep_points","responsiveness_points","exertion_points"] if c in st.columns]
    st_a = st.groupby(KEY)[st_num].mean().reset_index()
    st_a.columns = KEY + ["st_"+c for c in st_num]
    h = h.merge(st_a, on=KEY, how="left")

    # ── Active Minutes ──────────────────────────────────────────────────────
    am = pd.read_csv(os.path.join(BASE, "active_minutes.csv"))
    am_a = am.groupby(KEY)[["sedentary","lightly","moderately","very"]].mean().reset_index()
    am_a.columns = KEY + ["am_sedentary","am_lightly","am_moderately","am_very"]
    h = h.merge(am_a, on=KEY, how="left")

    # ── P2: Wrist Temperature (NEW) ─────────────────────────────────────────
    wt_path = os.path.join(BASE, "wrist_temperature.csv")
    if os.path.exists(wt_path):
        wt = pd.read_csv(wt_path)
        wt_num = [c for c in wt.select_dtypes(include=[np.number]).columns if c not in KEY+["id"]]
        if wt_num:
            wt_a = wt.groupby(KEY)[wt_num].agg(["mean","std"]).reset_index()
            wt_a.columns = KEY + [f"wt_{col}_{stat}" for col, stat in wt_a.columns[3:]]
            h = h.merge(wt_a, on=KEY, how="left")
            log(f"  + Added wrist temperature features: {len(wt_a.columns)-3}")

    # ── P2: Computed Temperature (NEW) ───────────────────────────────────────
    ct_path = os.path.join(BASE, "computed_temperature.csv")
    if os.path.exists(ct_path):
        ct = pd.read_csv(ct_path)
        ct_num = [c for c in ct.select_dtypes(include=[np.number]).columns if c not in KEY+["id"]]
        if ct_num:
            ct_a = ct.groupby(KEY)[ct_num].agg(["mean","std"]).reset_index()
            ct_a.columns = KEY + [f"ct_{col}_{stat}" for col, stat in ct_a.columns[3:]]
            h = h.merge(ct_a, on=KEY, how="left")
            log(f"  + Added computed temperature features: {len(ct_a.columns)-3}")

    # ── P2: Respiratory Rate (NEW) ───────────────────────────────────────────
    rr_path = os.path.join(BASE, "respiratory_rate_summary.csv")
    if os.path.exists(rr_path):
        rr = pd.read_csv(rr_path)
        rr_num = [c for c in rr.select_dtypes(include=[np.number]).columns if c not in KEY+["id"]]
        if rr_num:
            rr_a = rr.groupby(KEY)[rr_num].mean().reset_index()
            rr_a.columns = KEY + ["rr_"+c for c in rr_num]
            h = h.merge(rr_a, on=KEY, how="left")
            log(f"  + Added respiratory rate features: {len(rr_a.columns)-3}")

    # ── P2: VO2 Max (NEW) ────────────────────────────────────────────────────
    vo2_path = os.path.join(BASE, "demographic_vo2_max.csv")
    if os.path.exists(vo2_path):
        vo2 = pd.read_csv(vo2_path)
        vo2_num = [c for c in vo2.select_dtypes(include=[np.number]).columns if c not in KEY+["id"]]
        if vo2_num:
            vo2_a = vo2.groupby(KEY)[vo2_num].mean().reset_index()
            vo2_a.columns = KEY + ["vo2_"+c for c in vo2_num]
            h = h.merge(vo2_a, on=KEY, how="left")
            log(f"  + Added VO2 max features: {len(vo2_a.columns)-3}")

    # ── P2: Glucose (NEW) ────────────────────────────────────────────────────
    glc_path = os.path.join(BASE, "glucose.csv")
    if os.path.exists(glc_path):
        glc = pd.read_csv(glc_path)
        glc_num = [c for c in glc.select_dtypes(include=[np.number]).columns if c not in KEY+["id"]]
        if glc_num:
            glc_a = glc.groupby(KEY)[glc_num].agg(["mean","std","min","max"]).reset_index()
            glc_a.columns = KEY + [f"glc_{col}_{stat}" for col, stat in glc_a.columns[3:]]
            h = h.merge(glc_a, on=KEY, how="left")
            log(f"  + Added glucose features: {len(glc_a.columns)-3}")

    log(f"\n  Merged dataset shape: {h.shape}")
    return h


def add_temporal_features(df):
    """P1: Add rolling, lag, delta, and Fourier features per subject."""
    log("\n  Adding temporal features…")
    df = df.sort_values(["id", "study_interval", "day_in_study"]).copy()

    # Core hormone/physio columns for temporal features
    temporal_cols = ["lh", "estrogen", "pdg", "hrv_rmssd", "hrv_hf",
                     "sl_overall_score", "rhr_mean"]
    temporal_cols = [c for c in temporal_cols if c in df.columns]

    for col in temporal_cols:
        # Rolling averages
        df[f"{col}_roll3"] = df.groupby("id")[col].transform(
            lambda x: x.rolling(3, min_periods=1).mean())
        df[f"{col}_roll7"] = df.groupby("id")[col].transform(
            lambda x: x.rolling(7, min_periods=1).mean())
        # Rate of change (day-over-day delta)
        df[f"{col}_delta"] = df.groupby("id")[col].diff()
        # Lag features
        df[f"{col}_lag1"] = df.groupby("id")[col].shift(1)
        df[f"{col}_lag2"] = df.groupby("id")[col].shift(2)

    # Interaction features
    if "lh" in df.columns and "estrogen" in df.columns:
        df["lh_estrogen_ratio"] = df["lh"] / (df["estrogen"] + 1)
    if "sl_overall_score" in df.columns and "hrv_rmssd" in df.columns:
        df["sleep_hrv_interaction"] = df["sl_overall_score"] * df["hrv_rmssd"]
    if "am_lightly" in df.columns:
        active = df["am_lightly"] + df["am_moderately"]*2 + df["am_very"]*3
        df["active_sedentary_ratio"] = active / (df["am_sedentary"] + 1)

    # Fourier features for cyclic patterns (28-day cycle)
    df["fourier_sin28"] = np.sin(2 * np.pi * df["day_in_study"] / 28)
    df["fourier_cos28"] = np.cos(2 * np.pi * df["day_in_study"] / 28)

    n_new = sum(1 for c in df.columns if any(c.endswith(s) for s in
        ["_roll3","_roll7","_delta","_lag1","_lag2","_ratio","_interaction",
         "fourier_sin28","fourier_cos28"]))
    log(f"  + {n_new} temporal features added")
    return df


def engineer_labels(df):
    """Same label engineering as original pipeline."""
    score = pd.Series(0, index=df.index)
    score += (df["lh"] > df["lh"].quantile(0.75)).astype(int) * 2
    est_std = df.groupby("id")["estrogen"].transform("std")
    score += (est_std > est_std.quantile(0.75)).astype(int)
    is_luteal = df.get("phase_Luteal", pd.Series(0, index=df.index)) == 1
    score += (is_luteal & (df["pdg"] < df["pdg"].quantile(0.25))).astype(int) * 2
    if "fatigue_Very High" in df.columns: score += df["fatigue_Very High"].astype(int)
    for c in ["sleepissue_High","sleepissue_Very High"]:
        if c in df.columns: score += df[c].astype(int)
    score += (df["age"] >= 25).astype(int)
    df["perimenopause_risk"] = (score >= 3).astype(int)

    cog = pd.Series(0.0, index=df.index)
    if "phase_Menstrual" in df.columns: cog -= df["phase_Menstrual"] * 2
    if "phase_Luteal"    in df.columns: cog -= df["phase_Luteal"]    * 1
    if "phase_Fertility" in df.columns: cog += df["phase_Fertility"] * 2
    if "sl_overall_score" in df.columns:
        cog += (df["sl_overall_score"] >  0.5).astype(int)
        cog -= (df["sl_overall_score"] < -0.5).astype(int)
    if "hrv_rmssd" in df.columns:
        cog += (df["hrv_rmssd"] > df["hrv_rmssd"].quantile(0.75)).astype(int)
    for c in ["stress_High","stress_Very High"]:
        if c in df.columns: cog -= df[c].astype(int) * 2
    for c in ["stress_Low","stress_Very Low/Little"]:
        if c in df.columns: cog += df[c].astype(int)
    if "sl_restlessness" in df.columns:
        cog -= (df["sl_restlessness"] > df["sl_restlessness"].quantile(0.75)).astype(int)
    df["cognitive_load"] = pd.cut(cog, bins=[-np.inf,-0.5,1.5,np.inf],
                                  labels=[0,1,2]).astype(int)
    return df


DROP_COLS = ["id","study_interval","day_in_study","is_weekend",
             "perimenopause_risk","cognitive_load","birth_year","phase"]

def get_Xy(df, target):
    drop = DROP_COLS + [c for c in DROP_COLS] + [target]
    cols = [c for c in df.select_dtypes(include=[np.number]).columns if c not in drop]
    X = df[cols].copy()
    medians = X.median()
    X = X.fillna(medians)
    return X, df[target], df["id"], medians


# ═══════════════════════════════════════════════════════════════════════════
# SECTION 2: LOSO CROSS-VALIDATION (P0)
# ═══════════════════════════════════════════════════════════════════════════
def run_loso(X, y, groups, model, model_name, task_name, n_classes):
    """Leave-One-Subject-Out cross-validation."""
    logo = LeaveOneGroupOut()
    n_subjects = groups.nunique()

    all_preds = np.zeros(len(y))
    all_probs = np.zeros((len(y), n_classes))
    fold_f1s  = []

    for fold_i, (train_idx, test_idx) in enumerate(logo.split(X, y, groups)):
        X_tr, X_te = X.iloc[train_idx], X.iloc[test_idx]
        y_tr, y_te = y.iloc[train_idx], y.iloc[test_idx]

        # SMOTE on training fold (P1)
        try:
            smote = SMOTE(random_state=42, k_neighbors=min(5, y_tr.value_counts().min()-1))
            X_tr_res, y_tr_res = smote.fit_resample(X_tr, y_tr)
        except Exception:
            X_tr_res, y_tr_res = X_tr, y_tr

        # Impute
        imp = SimpleImputer(strategy="median")
        X_tr_imp = pd.DataFrame(imp.fit_transform(X_tr_res), columns=X_tr.columns)
        X_te_imp = pd.DataFrame(imp.transform(X_te), columns=X_te.columns)

        model_clone = model.__class__(**model.get_params())
        model_clone.fit(X_tr_imp, y_tr_res)

        preds = model_clone.predict(X_te_imp)
        probs = model_clone.predict_proba(X_te_imp)

        all_preds[test_idx] = preds
        all_probs[test_idx, :probs.shape[1]] = probs

        f1 = f1_score(y_te, preds, average="weighted")
        fold_f1s.append(f1)

    # Overall metrics
    acc  = accuracy_score(y, all_preds)
    f1_w = f1_score(y, all_preds, average="weighted")
    f1_m = f1_score(y, all_preds, average="macro")

    try:
        if n_classes == 2:
            auc = roc_auc_score(y, all_probs[:, 1])
            pr_auc = average_precision_score(y, all_probs[:, 1])
        else:
            y_bin = label_binarize(y, classes=sorted(y.unique()))
            auc = roc_auc_score(y_bin, all_probs[:,:y_bin.shape[1]], multi_class="ovr", average="weighted")
            pr_auc = np.mean([average_precision_score(y_bin[:, i], all_probs[:, i])
                              for i in range(y_bin.shape[1])])
    except Exception:
        auc = pr_auc = float("nan")

    log(f"\n  {model_name} — LOSO CV ({n_subjects} subjects):")
    log(f"    Accuracy      : {acc:.4f}")
    log(f"    F1 Weighted   : {f1_w:.4f}")
    log(f"    F1 Macro      : {f1_m:.4f}")
    log(f"    ROC-AUC       : {auc:.4f}")
    log(f"    PR-AUC        : {pr_auc:.4f}")
    log(f"    Per-subj F1   : {np.mean(fold_f1s):.4f} ± {np.std(fold_f1s):.4f}")

    return {
        "model": model_name, "accuracy": acc, "f1_weighted": f1_w,
        "f1_macro": f1_m, "roc_auc": auc, "pr_auc": pr_auc,
        "loso_f1_mean": np.mean(fold_f1s), "loso_f1_std": np.std(fold_f1s),
        "fold_f1s": fold_f1s, "all_preds": all_preds, "all_probs": all_probs,
    }


# ═══════════════════════════════════════════════════════════════════════════
# SECTION 3: OPTUNA HYPERPARAMETER OPTIMISATION (P2)
# ═══════════════════════════════════════════════════════════════════════════
def optuna_xgb(X, y, n_classes, n_trials=50):
    """Bayesian HPO for XGBoost."""
    log("\n  Running Optuna for XGBoost (50 trials)…")
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    def objective(trial):
        params = {
            "n_estimators":    trial.suggest_int("n_estimators", 100, 800),
            "max_depth":       trial.suggest_int("max_depth", 3, 12),
            "learning_rate":   trial.suggest_float("lr", 0.01, 0.3, log=True),
            "subsample":       trial.suggest_float("subsample", 0.6, 1.0),
            "colsample_bytree":trial.suggest_float("colsample", 0.5, 1.0),
            "reg_alpha":       trial.suggest_float("alpha", 1e-8, 10, log=True),
            "reg_lambda":      trial.suggest_float("lambda", 1e-8, 10, log=True),
            "min_child_weight":trial.suggest_int("min_child_weight", 1, 10),
            "random_state": 42, "verbosity": 0, "n_jobs": -1,
            "eval_metric": "mlogloss" if n_classes > 2 else "logloss",
        }
        pipe = Pipeline([("imp", SimpleImputer(strategy="median")),
                         ("clf", XGBClassifier(**params))])
        scores = cross_val_score(pipe, X, y, cv=cv, scoring="f1_weighted", n_jobs=-1)
        return scores.mean()

    study = optuna.create_study(direction="maximize")
    study.optimize(objective, n_trials=n_trials, show_progress_bar=False)

    log(f"    Best trial F1: {study.best_value:.4f}")
    log(f"    Best params: {study.best_params}")

    best_p = study.best_params
    return XGBClassifier(
        n_estimators=best_p["n_estimators"], max_depth=best_p["max_depth"],
        learning_rate=best_p["lr"], subsample=best_p["subsample"],
        colsample_bytree=best_p["colsample"], reg_alpha=best_p["alpha"],
        reg_lambda=best_p["lambda"], min_child_weight=best_p["min_child_weight"],
        random_state=42, verbosity=0, n_jobs=-1,
        eval_metric="mlogloss" if n_classes > 2 else "logloss",
    )


def optuna_lgbm(X, y, n_classes, n_trials=50):
    """Bayesian HPO for LightGBM."""
    log("\n  Running Optuna for LightGBM (50 trials)…")
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    def objective(trial):
        params = {
            "n_estimators":    trial.suggest_int("n_estimators", 100, 800),
            "max_depth":       trial.suggest_int("max_depth", 3, 15),
            "learning_rate":   trial.suggest_float("lr", 0.01, 0.3, log=True),
            "subsample":       trial.suggest_float("subsample", 0.6, 1.0),
            "colsample_bytree":trial.suggest_float("colsample", 0.5, 1.0),
            "reg_alpha":       trial.suggest_float("alpha", 1e-8, 10, log=True),
            "reg_lambda":      trial.suggest_float("lambda", 1e-8, 10, log=True),
            "num_leaves":      trial.suggest_int("num_leaves", 15, 100),
            "min_child_samples":trial.suggest_int("min_child_samples", 5, 50),
            "class_weight": "balanced", "random_state": 42,
            "verbosity": -1, "n_jobs": -1,
        }
        pipe = Pipeline([("imp", SimpleImputer(strategy="median")),
                         ("clf", LGBMClassifier(**params))])
        scores = cross_val_score(pipe, X, y, cv=cv, scoring="f1_weighted", n_jobs=-1)
        return scores.mean()

    study = optuna.create_study(direction="maximize")
    study.optimize(objective, n_trials=n_trials, show_progress_bar=False)

    log(f"    Best trial F1: {study.best_value:.4f}")
    log(f"    Best params: {study.best_params}")

    bp = study.best_params
    return LGBMClassifier(
        n_estimators=bp["n_estimators"], max_depth=bp["max_depth"],
        learning_rate=bp["lr"], subsample=bp["subsample"],
        colsample_bytree=bp["colsample"], reg_alpha=bp["alpha"],
        reg_lambda=bp["lambda"], num_leaves=bp["num_leaves"],
        min_child_samples=bp["min_child_samples"],
        class_weight="balanced", random_state=42, verbosity=-1, n_jobs=-1,
    )


# ═══════════════════════════════════════════════════════════════════════════
# SECTION 4: SHAP EXPLAINABILITY (P0)
# ═══════════════════════════════════════════════════════════════════════════
def generate_shap(model, X, feature_names, task_tag, model_name):
    """Generate SHAP beeswarm, waterfall, and dependence plots."""
    log(f"\n  Generating SHAP plots for {model_name} ({task_tag})…")

    imp = SimpleImputer(strategy="median")
    X_imp = pd.DataFrame(imp.fit_transform(X), columns=feature_names)

    model_fitted = model.__class__(**model.get_params())
    model_fitted.fit(X_imp, y_global)  # uses global y
    explainer = shap.TreeExplainer(model_fitted)
    shap_values = explainer.shap_values(X_imp.iloc[:500])

    # Handle multi-class SHAP (returns list)
    if isinstance(shap_values, list):
        # Use class with highest average absolute SHAP
        sv = shap_values[np.argmax([np.abs(s).mean() for s in shap_values])]
    else:
        sv = shap_values

    # Beeswarm
    fig, ax = plt.subplots(figsize=(12, 8))
    shap.summary_plot(sv, X_imp.iloc[:500], feature_names=feature_names,
                      show=False, max_display=20)
    plt.title(f"SHAP Feature Impact — {model_name}\n({task_tag})",
              fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTDIR, f"shap_beeswarm_{task_tag}.png"),
                dpi=150, bbox_inches="tight")
    plt.close("all")

    # Bar plot (mean |SHAP|)
    fig, ax = plt.subplots(figsize=(10, 7))
    shap.summary_plot(sv, X_imp.iloc[:500], feature_names=feature_names,
                      plot_type="bar", show=False, max_display=20)
    plt.title(f"SHAP Mean Absolute Impact — {model_name}\n({task_tag})",
              fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTDIR, f"shap_bar_{task_tag}.png"),
                dpi=150, bbox_inches="tight")
    plt.close("all")

    # Waterfall for a single subject (first high-risk sample)
    try:
        exp = shap.Explanation(
            values=sv[0], base_values=explainer.expected_value
            if not isinstance(explainer.expected_value, list)
            else explainer.expected_value[1],
            data=X_imp.iloc[0].values, feature_names=feature_names
        )
        fig, ax = plt.subplots(figsize=(10, 8))
        shap.waterfall_plot(exp, show=False, max_display=15)
        plt.title(f"SHAP Waterfall (Individual Prediction) — {task_tag}",
                  fontsize=11, fontweight="bold")
        plt.tight_layout()
        plt.savefig(os.path.join(OUTDIR, f"shap_waterfall_{task_tag}.png"),
                    dpi=150, bbox_inches="tight")
        plt.close("all")
    except Exception as e:
        log(f"    (Waterfall skipped: {e})")

    log(f"    SHAP plots saved → outputs/improvements/shap_*_{task_tag}.png")


# ═══════════════════════════════════════════════════════════════════════════
# SECTION 5: CALIBRATION (P1)
# ═══════════════════════════════════════════════════════════════════════════
def calibration_analysis(model, X, y, task_tag, model_name, n_classes):
    """Calibrate model and generate reliability diagram."""
    log(f"\n  Calibrating {model_name} ({task_tag})…")

    imp = SimpleImputer(strategy="median")
    X_imp = pd.DataFrame(imp.fit_transform(X), columns=X.columns)

    pipe = Pipeline([("imp", SimpleImputer(strategy="median")),
                     ("clf", model)])

    cal_model = CalibratedClassifierCV(pipe, cv=5, method="isotonic")
    cal_model.fit(X_imp, y)

    probs_uncal = cross_val_predict(pipe, X_imp, y,
                                     cv=StratifiedKFold(5, shuffle=True, random_state=42),
                                     method="predict_proba")
    probs_cal   = cross_val_predict(cal_model, X_imp, y,
                                     cv=StratifiedKFold(5, shuffle=True, random_state=42),
                                     method="predict_proba")

    if n_classes == 2:
        fig, ax = plt.subplots(figsize=(7, 7))
        frac_uncal, mean_uncal = calibration_curve(y, probs_uncal[:,1], n_bins=10)
        frac_cal, mean_cal     = calibration_curve(y, probs_cal[:,1], n_bins=10)
        ax.plot(mean_uncal, frac_uncal, "s-", label="Before calibration", color="#E74C3C")
        ax.plot(mean_cal, frac_cal, "o-", label="After calibration (isotonic)", color="#2ECC71")
        ax.plot([0,1],[0,1], "k--", label="Perfectly calibrated")
        ax.set_xlabel("Mean predicted probability")
        ax.set_ylabel("Fraction of positives")
        ax.set_title(f"Calibration Curve — {model_name}\n({task_tag})",
                      fontsize=12, fontweight="bold")
        ax.legend()
        ax.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig(os.path.join(OUTDIR, f"calibration_{task_tag}.png"), dpi=150)
        plt.close()
        log(f"    Calibration plot saved → outputs/improvements/calibration_{task_tag}.png")

    # Save calibrated model
    joblib.dump(cal_model, os.path.join(OUTDIR, f"calibrated_{task_tag}.joblib"))
    log(f"    Calibrated model saved → outputs/improvements/calibrated_{task_tag}.joblib")
    return cal_model


# ═══════════════════════════════════════════════════════════════════════════
# SECTION 6: ENSEMBLE STACKING (P2)
# ═══════════════════════════════════════════════════════════════════════════
def ensemble_stack(X, y, groups, n_classes, task_tag):
    """Stack RF + LR + XGB + LGBM into a meta-learner."""
    log(f"\n  Building ensemble stack for {task_tag}…")

    imp = SimpleImputer(strategy="median")
    X_imp = pd.DataFrame(imp.fit_transform(X), columns=X.columns)

    base_models = {
        "RF":   RandomForestClassifier(n_estimators=200, max_depth=10,
                                       class_weight="balanced", random_state=42, n_jobs=-1),
        "LR":   LogisticRegression(max_iter=2000, class_weight="balanced",
                                    random_state=42, n_jobs=-1),
        "XGB":  XGBClassifier(n_estimators=200, max_depth=6, learning_rate=0.1,
                               random_state=42, verbosity=0, n_jobs=-1),
        "LGBM": LGBMClassifier(n_estimators=200, max_depth=8, learning_rate=0.1,
                                class_weight="balanced", random_state=42,
                                verbosity=-1, n_jobs=-1),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    meta_features = np.zeros((len(y), len(base_models) * n_classes))

    for i, (name, model) in enumerate(base_models.items()):
        probs = cross_val_predict(model, X_imp, y, cv=cv, method="predict_proba")
        meta_features[:, i*n_classes:(i+1)*n_classes] = probs

    # Meta-learner
    meta_lr = LogisticRegression(max_iter=1000, random_state=42)
    meta_scores = cross_val_score(meta_lr, meta_features, y, cv=cv,
                                   scoring="f1_weighted")

    log(f"    Stack F1 (CV): {meta_scores.mean():.4f} ± {meta_scores.std():.4f}")

    # LOSO for the stack
    logo = LeaveOneGroupOut()
    stack_preds = np.zeros(len(y))
    fold_f1s = []

    for train_idx, test_idx in logo.split(meta_features, y, groups):
        mf_tr, mf_te = meta_features[train_idx], meta_features[test_idx]
        y_tr, y_te   = y.iloc[train_idx], y.iloc[test_idx]
        ml = LogisticRegression(max_iter=1000, random_state=42)
        ml.fit(mf_tr, y_tr)
        p = ml.predict(mf_te)
        stack_preds[test_idx] = p
        fold_f1s.append(f1_score(y_te, p, average="weighted"))

    f1_w = f1_score(y, stack_preds, average="weighted")
    log(f"    Stack LOSO F1: {f1_w:.4f} (per-subj: {np.mean(fold_f1s):.4f} ± {np.std(fold_f1s):.4f})")

    return {
        "model": "Ensemble Stack", "f1_weighted": f1_w,
        "loso_f1_mean": np.mean(fold_f1s), "loso_f1_std": np.std(fold_f1s),
        "accuracy": accuracy_score(y, stack_preds),
        "f1_macro": f1_score(y, stack_preds, average="macro"),
    }


# ═══════════════════════════════════════════════════════════════════════════
# SECTION 7: FAIRNESS AUDIT (P3)
# ═══════════════════════════════════════════════════════════════════════════
def fairness_audit(model, X, y, df, task_tag, model_name, n_classes):
    """Check performance across age groups."""
    log(f"\n  Fairness audit for {model_name} ({task_tag})…")

    imp = SimpleImputer(strategy="median")
    X_imp = pd.DataFrame(imp.fit_transform(X), columns=X.columns)

    model_f = model.__class__(**model.get_params())
    model_f.fit(X_imp, y)

    age_bins = pd.cut(df["age"], bins=[17, 20, 24, 30],
                      labels=["18-20", "21-24", "25-29"])
    preds = model_f.predict(X_imp)

    results = []
    for grp_name, idx in df.groupby(age_bins).groups.items():
        idx = idx.intersection(X.index)
        if len(idx) < 10: continue
        y_g = y.loc[idx]
        p_g = preds[X.index.get_indexer(idx)]
        f1  = f1_score(y_g, p_g, average="weighted")
        acc = accuracy_score(y_g, p_g)
        results.append({"age_group": grp_name, "n_samples": len(idx),
                        "accuracy": round(acc, 4), "f1_weighted": round(f1, 4)})

    fair_df = pd.DataFrame(results)
    log(fair_df.to_string(index=False))

    # Plot
    fig, ax = plt.subplots(figsize=(8, 5))
    x = np.arange(len(fair_df))
    bars = ax.bar(x, fair_df["f1_weighted"],
                  color=["#3498DB","#2ECC71","#E74C3C"], width=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(fair_df["age_group"])
    ax.set_ylabel("F1 Weighted")
    ax.set_title(f"Fairness Audit — {model_name} ({task_tag})\nPerformance by Age Group",
                 fontweight="bold")
    for bar, val in zip(bars, fair_df["f1_weighted"]):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.005,
                f"{val:.3f}", ha="center", fontweight="bold", fontsize=10)
    ax.set_ylim(0, 1.05)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTDIR, f"fairness_{task_tag}.png"), dpi=150)
    plt.close()

    fair_df.to_csv(os.path.join(OUTDIR, f"fairness_{task_tag}.csv"), index=False)
    return fair_df


# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════
def main():
    global y_global

    log("="*64)
    log("  FEMORA AI — COMPREHENSIVE MODEL IMPROVEMENT PIPELINE")
    log("="*64)
    t0 = time.time()

    # ── Load & engineer ──────────────────────────────────────────────────
    df = load_all_data()
    df = add_temporal_features(df)
    df = engineer_labels(df)
    log(f"\n  Final dataset: {df.shape[0]} rows × {df.shape[1]} cols")

    # ══════════════════════════════════════════════════════════════════════
    # TASK 1: Perimenopause Risk
    # ══════════════════════════════════════════════════════════════════════
    log("\n\n" + "="*64)
    log("  TASK 1: PERIMENOPAUSE RISK PREDICTOR")
    log("="*64)

    X_pm, y_pm, groups_pm, _ = get_Xy(df, "perimenopause_risk")
    y_global = y_pm
    log(f"  Features: {X_pm.shape[1]} | Samples: {len(y_pm)}")
    log(f"  Class dist: {dict(y_pm.value_counts().sort_index())}")

    # P2: Optuna HPO
    xgb_opt_pm = optuna_xgb(X_pm, y_pm, n_classes=2, n_trials=50)
    lgbm_opt_pm = optuna_lgbm(X_pm, y_pm, n_classes=2, n_trials=50)

    # P0: LOSO
    log("\n  ── LOSO Cross-Validation ──")
    pm_results = []

    models_pm = {
        "XGBoost (Optuna)": xgb_opt_pm,
        "LightGBM (Optuna)": lgbm_opt_pm,
        "Random Forest": RandomForestClassifier(n_estimators=300, max_depth=10,
                           class_weight="balanced", random_state=42, n_jobs=-1),
        "Logistic Regression": LogisticRegression(max_iter=2000, class_weight="balanced",
                                                   random_state=42, n_jobs=-1),
    }

    for name, model in models_pm.items():
        res = run_loso(X_pm, y_pm, groups_pm, model, name, "Perimenopause", 2)
        pm_results.append(res)

    # P2: Ensemble
    stack_pm = ensemble_stack(X_pm, y_pm, groups_pm, 2, "Perimenopause")
    pm_results.append(stack_pm)

    # P0: SHAP
    generate_shap(xgb_opt_pm, X_pm, X_pm.columns.tolist(), "perimenopause", "XGBoost (Optuna)")

    # P1: Calibration
    calibration_analysis(xgb_opt_pm, X_pm, y_pm, "perimenopause", "XGBoost", 2)

    # P3: Fairness
    fairness_audit(xgb_opt_pm, X_pm, y_pm, df, "perimenopause", "XGBoost", 2)

    # Results table
    pm_df = pd.DataFrame(pm_results)
    cols_show = ["model","accuracy","f1_weighted","f1_macro","roc_auc","pr_auc","loso_f1_mean","loso_f1_std"]
    cols_show = [c for c in cols_show if c in pm_df.columns]
    log("\n\n  ── Perimenopause: Improved Model Comparison ──")
    log(pm_df[cols_show].round(4).to_string(index=False))
    pm_df[cols_show].to_csv(os.path.join(OUTDIR, "comparison_perimenopause_improved.csv"), index=False)

    # P1: Statistical significance
    log("\n  ── Statistical Significance (paired t-test on LOSO folds) ──")
    for i in range(len(pm_results)):
        for j in range(i+1, len(pm_results)):
            if "fold_f1s" not in pm_results[i] or "fold_f1s" not in pm_results[j]:
                continue
            f1s_i = pm_results[i]["fold_f1s"]
            f1s_j = pm_results[j]["fold_f1s"]
            min_len = min(len(f1s_i), len(f1s_j))
            if min_len < 3: continue
            t, p = ttest_rel(f1s_i[:min_len], f1s_j[:min_len])
            sig = "✅ Significant" if p < 0.05 else "❌ Not significant"
            log(f"    {pm_results[i]['model']} vs {pm_results[j]['model']}: p={p:.4f} {sig}")

    # ══════════════════════════════════════════════════════════════════════
    # TASK 2: Cognitive Load
    # ══════════════════════════════════════════════════════════════════════
    log("\n\n" + "="*64)
    log("  TASK 2: COGNITIVE DYNAMIC LOAD SCHEDULER")
    log("="*64)

    X_cog, y_cog, groups_cog, _ = get_Xy(df, "cognitive_load")
    y_global = y_cog
    log(f"  Features: {X_cog.shape[1]} | Samples: {len(y_cog)}")
    log(f"  Class dist: {dict(y_cog.value_counts().sort_index())}")

    # P2: Optuna HPO
    xgb_opt_cog = optuna_xgb(X_cog, y_cog, n_classes=3, n_trials=50)
    lgbm_opt_cog = optuna_lgbm(X_cog, y_cog, n_classes=3, n_trials=50)

    # P0: LOSO
    log("\n  ── LOSO Cross-Validation ──")
    cog_results = []

    models_cog = {
        "XGBoost (Optuna)": xgb_opt_cog,
        "LightGBM (Optuna)": lgbm_opt_cog,
        "Random Forest": RandomForestClassifier(n_estimators=300, max_depth=None,
                           class_weight="balanced", random_state=42, n_jobs=-1),
        "Logistic Regression": LogisticRegression(max_iter=2000, class_weight="balanced",
                                                   random_state=42, n_jobs=-1),
    }

    for name, model in models_cog.items():
        res = run_loso(X_cog, y_cog, groups_cog, model, name, "Cognitive Load", 3)
        cog_results.append(res)

    # P2: Ensemble
    stack_cog = ensemble_stack(X_cog, y_cog, groups_cog, 3, "Cognitive Load")
    cog_results.append(stack_cog)

    # P0: SHAP
    generate_shap(lgbm_opt_cog, X_cog, X_cog.columns.tolist(), "cognitive_load", "LightGBM (Optuna)")

    # P1: Calibration
    calibration_analysis(lgbm_opt_cog, X_cog, y_cog, "cognitive_load", "LightGBM", 3)

    # P3: Fairness
    fairness_audit(lgbm_opt_cog, X_cog, y_cog, df, "cognitive_load", "LightGBM", 3)

    # Results table
    cog_df = pd.DataFrame(cog_results)
    cols_show2 = [c for c in cols_show if c in cog_df.columns]
    log("\n\n  ── Cognitive Load: Improved Model Comparison ──")
    log(cog_df[cols_show2].round(4).to_string(index=False))
    cog_df[cols_show2].to_csv(os.path.join(OUTDIR, "comparison_cognitive_load_improved.csv"), index=False)

    # P1: Statistical significance
    log("\n  ── Statistical Significance (paired t-test on LOSO folds) ──")
    for i in range(len(cog_results)):
        for j in range(i+1, len(cog_results)):
            if "fold_f1s" not in cog_results[i] or "fold_f1s" not in cog_results[j]:
                continue
            f1s_i = cog_results[i]["fold_f1s"]
            f1s_j = cog_results[j]["fold_f1s"]
            min_len = min(len(f1s_i), len(f1s_j))
            if min_len < 3: continue
            t, p = ttest_rel(f1s_i[:min_len], f1s_j[:min_len])
            sig = "✅ Significant" if p < 0.05 else "❌ Not significant"
            log(f"    {cog_results[i]['model']} vs {cog_results[j]['model']}: p={p:.4f} {sig}")

    # ══════════════════════════════════════════════════════════════════════
    # GRAND COMPARISON: Before vs After
    # ══════════════════════════════════════════════════════════════════════
    log("\n\n" + "="*64)
    log("  BEFORE vs AFTER COMPARISON")
    log("="*64)
    log("\n  BEFORE (original pipeline — standard 80/20 split):")
    log("    Perimenopause XGBoost: F1=0.9423, AUC=0.9707")
    log("    Cognitive LightGBM:    F1=0.9797, AUC=0.9969")
    log("\n  AFTER (improved — LOSO + temporal features + Optuna + SMOTE):")
    best_pm  = max(pm_results, key=lambda r: r.get("f1_weighted", 0))
    best_cog = max(cog_results, key=lambda r: r.get("f1_weighted", 0))
    log(f"    Perimenopause {best_pm['model']}: F1={best_pm['f1_weighted']:.4f}, AUC={best_pm.get('roc_auc','N/A')}")
    log(f"    Cognitive {best_cog['model']}: F1={best_cog['f1_weighted']:.4f}, AUC={best_cog.get('roc_auc','N/A')}")
    log(f"\n  NOTE: LOSO validation is STRICTER than random 80/20 split.")
    log(f"  Lower numbers under LOSO = more honest, generalisable metrics.")

    elapsed = time.time() - t0
    log(f"\n  ⏱️  Total time: {elapsed/60:.1f} minutes")

    # Save report
    with open(os.path.join(OUTDIR, "improvement_report.txt"), "w") as f:
        f.write("\n".join(report))

    log(f"\n  📄 Full report → outputs/improvements/improvement_report.txt")
    log(f"  📊 All plots  → outputs/improvements/")
    log("  🎉 All improvements complete!")


if __name__ == "__main__":
    main()
