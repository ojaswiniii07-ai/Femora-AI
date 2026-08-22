"""
Model Comparison – MCPhases Dataset
=====================================
Trains 3 additional classifiers (Logistic Regression, XGBoost, LightGBM)
on the same two tasks as the Random Forest baseline:
  - Model 1: Perimenopause Risk Predictor (binary)
  - Model 2: Cognitive Dynamic Load Scheduler (3-class)

Then produces a unified comparison table + plots across all 4 models.
"""

import os, warnings
import pandas as pd
import numpy as np
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.linear_model    import LogisticRegression
from sklearn.ensemble        import RandomForestClassifier
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score
from sklearn.metrics         import (
    classification_report, confusion_matrix,
    roc_auc_score, f1_score, accuracy_score, ConfusionMatrixDisplay
)
from sklearn.preprocessing   import label_binarize
from sklearn.pipeline        import Pipeline
from sklearn.impute          import SimpleImputer
from xgboost  import XGBClassifier
from lightgbm import LGBMClassifier


warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────────────────────────────────────
# Paths
# ─────────────────────────────────────────────────────────────────────────────
BASE   = os.path.dirname(os.path.abspath(__file__))
TRAIN  = os.path.join(BASE, "cleaned", "train")
TEST   = os.path.join(BASE, "cleaned", "test")
MODELS = os.path.join(BASE, "models")
os.makedirs(MODELS, exist_ok=True)

REPORT_PATH = os.path.join(MODELS, "comparison_report.txt")
report_lines = []

def log(msg=""):
    print(msg)
    report_lines.append(msg)

# ─────────────────────────────────────────────────────────────────────────────
# Data loading & label engineering (same as RF script)
# ─────────────────────────────────────────────────────────────────────────────
def load_and_merge(split="train"):
    d   = TRAIN if split == "train" else TEST
    key = ["id", "study_interval", "day_in_study"]

    h = pd.read_csv(os.path.join(d, "hormones_and_selfreport.csv"))

    s = pd.read_csv(os.path.join(d, "subject-info.csv"))[["id","birth_year"]]
    s["age"] = 2022 - s["birth_year"]
    h = h.merge(s[["id","age"]], on="id", how="left")

    sl = pd.read_csv(os.path.join(d, "sleep_score.csv"))
    sl_agg = sl.groupby(key)[
        ["overall_score","composition_score","revitalization_score",
         "duration_score","deep_sleep_in_minutes","restlessness"]
    ].mean().reset_index()
    sl_agg.columns = key + ["sl_"+c for c in
        ["overall_score","composition_score","revitalization_score",
         "duration_score","deep_sleep_in_minutes","restlessness"]]
    h = h.merge(sl_agg, on=key, how="left")

    rhr = pd.read_csv(os.path.join(d, "resting_heart_rate.csv"))
    rhr_agg = rhr.groupby(key)["value"].mean().reset_index().rename(columns={"value":"rhr_mean"})
    h = h.merge(rhr_agg, on=key, how="left")

    hrv = pd.read_csv(os.path.join(d, "heart_rate_variability_details.csv"))
    hrv_agg = hrv.groupby(key)[["rmssd","coverage","low_frequency","high_frequency"]].mean().reset_index()
    hrv_agg.columns = key + ["hrv_rmssd","hrv_coverage","hrv_lf","hrv_hf"]
    h = h.merge(hrv_agg, on=key, how="left")

    st = pd.read_csv(os.path.join(d, "stress_score.csv"))
    st_num = [c for c in ["stress_score","sleep_points","responsiveness_points","exertion_points"] if c in st.columns]
    st_agg = st.groupby(key)[st_num].mean().reset_index()
    st_agg.columns = key + ["st_"+c for c in st_num]
    h = h.merge(st_agg, on=key, how="left")

    am = pd.read_csv(os.path.join(d, "active_minutes.csv"))
    am_agg = am.groupby(key)[["sedentary","lightly","moderately","very"]].mean().reset_index()
    am_agg.columns = key + ["am_sedentary","am_lightly","am_moderately","am_very"]
    h = h.merge(am_agg, on=key, how="left")

    num_cols = h.select_dtypes(include=[np.number]).columns
    h[num_cols] = h[num_cols].fillna(h[num_cols].median())
    return h


def engineer_labels(df):
    # ── Perimenopause Risk ──────────────────────────────────────────────────
    score = pd.Series(0, index=df.index)
    score += (df["lh"] > df["lh"].quantile(0.75)).astype(int) * 2
    est_std = df.groupby("id")["estrogen"].transform("std")
    score += (est_std > est_std.quantile(0.75)).astype(int)
    is_luteal = df.get("phase_Luteal", pd.Series(0, index=df.index)) == 1
    score += (is_luteal & (df["pdg"] < df["pdg"].quantile(0.25))).astype(int) * 2
    if "fatigue_Very High"   in df.columns: score += df["fatigue_Very High"].astype(int)
    for c in ["sleepissue_High","sleepissue_Very High"]:
        if c in df.columns: score += df[c].astype(int)
    score += (df["age"] >= 25).astype(int)
    df["perimenopause_risk"] = (score >= 3).astype(int)

    # ── Cognitive Load ──────────────────────────────────────────────────────
    cog = pd.Series(0.0, index=df.index)
    if "phase_Menstrual"  in df.columns: cog -= df["phase_Menstrual"]  * 2
    if "phase_Luteal"     in df.columns: cog -= df["phase_Luteal"]     * 1
    if "phase_Fertility"  in df.columns: cog += df["phase_Fertility"]  * 2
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
             "perimenopause_risk","cognitive_load","birth_year"]

def get_features(df, target, train_medians=None):
    drop = DROP_COLS + [target]
    cols = [c for c in df.select_dtypes(include=[np.number]).columns if c not in drop]
    X = df[cols].copy()
    if train_medians is None:
        train_medians = X.median()
    X = X.fillna(train_medians)
    return X, df[target], train_medians


# ─────────────────────────────────────────────────────────────────────────────
# Model zoo
# ─────────────────────────────────────────────────────────────────────────────
def build_models(n_classes):
    imputer = SimpleImputer(strategy="median")
    models = {
        "Logistic Regression": (
            Pipeline([("imp", SimpleImputer(strategy="median")),
                      ("clf", LogisticRegression(max_iter=2000, random_state=42,
                                                 class_weight="balanced", n_jobs=-1))]),
            {"clf__C": [0.01, 0.1, 1.0, 10.0],
             "clf__solver": ["lbfgs"]}
        ),
        "XGBoost": (
            Pipeline([("imp", SimpleImputer(strategy="median")),
                      ("clf", XGBClassifier(random_state=42, verbosity=0, n_jobs=-1,
                                            eval_metric="mlogloss" if n_classes > 2 else "logloss"))]),
            {"clf__n_estimators": [100, 300],
             "clf__max_depth":    [4, 8],
             "clf__learning_rate":[0.05, 0.1]}
        ),
        "LightGBM": (
            Pipeline([("imp", SimpleImputer(strategy="median")),
                      ("clf", LGBMClassifier(random_state=42, class_weight="balanced",
                                             verbosity=-1, n_jobs=-1))]),
            {"clf__n_estimators":  [100, 300],
             "clf__max_depth":     [5, 10],
             "clf__learning_rate": [0.05, 0.1]}
        ),
    }
    return models

# ─────────────────────────────────────────────────────────────────────────────
# Train + evaluate a single model
# ─────────────────────────────────────────────────────────────────────────────
def train_and_evaluate(name, estimator, param_grid,
                       X_train, y_train, X_test, y_test,
                       label_names, tag):
    log(f"\n  ┌{'─'*56}┐")
    log(f"  │  {name:<54}│")
    log(f"  └{'─'*56}┘")

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    gs = GridSearchCV(estimator, param_grid, cv=cv,
                      scoring="f1_weighted", n_jobs=-1, verbose=0)
    gs.fit(X_train, y_train)
    best = gs.best_estimator_

    log(f"  Best params : {gs.best_params_}")
    log(f"  Best CV F1  : {gs.best_score_:.4f}")

    y_pred = best.predict(X_test)

    acc   = accuracy_score(y_test, y_pred)
    f1_w  = f1_score(y_test, y_pred, average="weighted")
    f1_m  = f1_score(y_test, y_pred, average="macro")

    # ROC-AUC
    try:
        if len(label_names) == 2:
            y_prob = best.predict_proba(X_test)[:, 1]
            auc = roc_auc_score(y_test, y_prob)
        else:
            classes = sorted(y_test.unique())
            y_bin   = label_binarize(y_test, classes=classes)
            y_prob  = best.predict_proba(X_test)
            auc = roc_auc_score(y_bin, y_prob, multi_class="ovr", average="weighted")
    except Exception:
        auc = float("nan")

    cv_scores = cross_val_score(best, X_test, y_test, cv=cv,
                                scoring="f1_weighted", n_jobs=-1)

    log(f"\n  Classification Report:")
    log(classification_report(y_test, y_pred, target_names=label_names))
    log(f"  Accuracy        : {acc:.4f}")
    log(f"  Weighted F1     : {f1_w:.4f}")
    log(f"  Macro F1        : {f1_m:.4f}")
    log(f"  ROC-AUC         : {auc:.4f}")
    log(f"  5-fold CV F1    : {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    # Confusion matrix
    cm  = confusion_matrix(y_test, y_pred)
    fig, ax = plt.subplots(figsize=(6, 5))
    ConfusionMatrixDisplay(cm, display_labels=label_names).plot(
        ax=ax, cmap="Blues", colorbar=False)
    ax.set_title(f"{name}\nConfusion Matrix", fontsize=11, fontweight="bold")
    plt.tight_layout()
    safe_name = name.lower().replace(" ", "_")
    plt.savefig(os.path.join(MODELS, f"cm_{tag}_{safe_name}.png"), dpi=150)
    plt.close()

    # Save model
    joblib.dump(best, os.path.join(MODELS, f"{tag}_{safe_name}.joblib"))

    return {
        "model":    name,
        "accuracy": round(acc,  4),
        "f1_weighted": round(f1_w, 4),
        "f1_macro":    round(f1_m, 4),
        "roc_auc":     round(auc,  4),
        "cv_f1_mean":  round(cv_scores.mean(), 4),
        "cv_f1_std":   round(cv_scores.std(),  4),
        "best_params": gs.best_params_,
    }

# ─────────────────────────────────────────────────────────────────────────────
# Comparison plots
# ─────────────────────────────────────────────────────────────────────────────
def plot_comparison(results_df, title, tag):
    metrics = ["accuracy", "f1_weighted", "f1_macro", "roc_auc"]
    labels  = ["Accuracy", "F1 Weighted", "F1 Macro", "ROC-AUC"]

    fig, axes = plt.subplots(1, len(metrics), figsize=(16, 5))
    palette   = ["#4C72B0","#DD8452","#55A868","#C44E52"]

    for ax, metric, label in zip(axes, metrics, labels):
        bars = ax.bar(results_df["model"], results_df[metric],
                      color=palette, width=0.55, edgecolor="white", linewidth=0.8)
        ax.set_ylim(max(0, results_df[metric].min() - 0.08), 1.02)
        ax.set_title(label, fontsize=11, fontweight="bold")
        ax.set_xticklabels(results_df["model"], rotation=25, ha="right", fontsize=8)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.2f}"))
        for bar, val in zip(bars, results_df[metric]):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.005,
                    f"{val:.3f}", ha="center", va="bottom", fontsize=8, fontweight="bold")
        ax.spines[["top","right"]].set_visible(False)

    fig.suptitle(title, fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    plt.savefig(os.path.join(MODELS, f"comparison_{tag}.png"), dpi=150, bbox_inches="tight")
    plt.close()
    log(f"  Comparison chart → models/comparison_{tag}.png")


def plot_cv_comparison(results_df, title, tag):
    fig, ax = plt.subplots(figsize=(8, 4))
    x = np.arange(len(results_df))
    bars = ax.bar(x, results_df["cv_f1_mean"], yerr=results_df["cv_f1_std"],
                  capsize=5, color=["#4C72B0","#DD8452","#55A868","#C44E52"],
                  width=0.55, edgecolor="white", linewidth=0.8, error_kw={"linewidth":2})
    ax.set_xticks(x)
    ax.set_xticklabels(results_df["model"], fontsize=10)
    ax.set_ylabel("5-Fold CV F1 (Weighted)")
    ax.set_title(f"{title}\n5-Fold CV F1 Comparison (mean ± std)", fontweight="bold")
    ax.set_ylim(max(0, results_df["cv_f1_mean"].min() - 0.1), 1.02)
    for bar, mean, std in zip(bars, results_df["cv_f1_mean"], results_df["cv_f1_std"]):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + std + 0.008,
                f"{mean:.3f}±{std:.3f}", ha="center", va="bottom", fontsize=8)
    ax.spines[["top","right"]].set_visible(False)
    plt.tight_layout()
    plt.savefig(os.path.join(MODELS, f"cv_comparison_{tag}.png"), dpi=150)
    plt.close()

# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    log("=" * 60)
    log("  MCPhases – Multi-Model Comparison Pipeline")
    log("  Models: Logistic Regression | XGBoost | LightGBM")
    log("  (+ Random Forest loaded from previous run)")
    log("=" * 60)

    # Load data
    log("\n[1/4] Loading & merging data…")
    train_df = load_and_merge("train")
    test_df  = load_and_merge("test")
    train_df = engineer_labels(train_df)
    test_df  = engineer_labels(test_df)
    log(f"  Train: {train_df.shape}  |  Test: {test_df.shape}")

    # Load RF results for baseline
    rf_pm  = joblib.load(os.path.join(MODELS, "perimenopause_rf_model.joblib"))
    rf_cog = joblib.load(os.path.join(MODELS, "cognitive_load_rf_model.joblib"))

    # ─────────────────────────────────────────────────────────────────────────
    # TASK 1: Perimenopause Risk
    # ─────────────────────────────────────────────────────────────────────────
    log("\n" + "=" * 60)
    log("  TASK 1: Perimenopause Risk Predictor")
    log("=" * 60)

    X_train_pm, y_train_pm, pm_medians = get_features(train_df, "perimenopause_risk")
    X_test_pm,  y_test_pm,  _          = get_features(test_df,  "perimenopause_risk", pm_medians)
    X_test_pm = X_test_pm.reindex(columns=X_train_pm.columns, fill_value=0)

    pm_results = []

    # RF baseline
    log("\n  [RF Baseline – loaded from previous run]")
    rf_pred_pm = rf_pm.predict(X_test_pm)
    pm_results.append({
        "model":       "Random Forest",
        "accuracy":    round(accuracy_score(y_test_pm, rf_pred_pm), 4),
        "f1_weighted": round(f1_score(y_test_pm, rf_pred_pm, average="weighted"), 4),
        "f1_macro":    round(f1_score(y_test_pm, rf_pred_pm, average="macro"), 4),
        "roc_auc":     round(roc_auc_score(y_test_pm, rf_pm.predict_proba(X_test_pm)[:,1]), 4),
        "cv_f1_mean":  round(cross_val_score(rf_pm, X_test_pm, y_test_pm,
                             cv=StratifiedKFold(5,shuffle=True,random_state=42),
                             scoring="f1_weighted",n_jobs=-1).mean(), 4),
        "cv_f1_std":   round(cross_val_score(rf_pm, X_test_pm, y_test_pm,
                             cv=StratifiedKFold(5,shuffle=True,random_state=42),
                             scoring="f1_weighted",n_jobs=-1).std(), 4),
    })

    # New models
    log("\n[2/4] Training new models for Perimenopause Risk…")
    for name, (est, pgrid) in build_models(n_classes=2).items():
        res = train_and_evaluate(name, est, pgrid,
                                 X_train_pm, y_train_pm,
                                 X_test_pm, y_test_pm,
                                 ["Low Risk","High Risk"], "perimenopause")
        pm_results.append(res)

    pm_df = pd.DataFrame(pm_results)[["model","accuracy","f1_weighted",
                                       "f1_macro","roc_auc",
                                       "cv_f1_mean","cv_f1_std"]]
    log("\n\n  ── Perimenopause Risk: Full Comparison ──")
    log(pm_df.to_string(index=False))
    pm_df.to_csv(os.path.join(MODELS, "comparison_perimenopause.csv"), index=False)
    plot_comparison(pm_df, "Perimenopause Risk Predictor – Model Comparison", "perimenopause")
    plot_cv_comparison(pm_df, "Perimenopause Risk Predictor", "perimenopause")

    # ─────────────────────────────────────────────────────────────────────────
    # TASK 2: Cognitive Dynamic Load
    # ─────────────────────────────────────────────────────────────────────────
    log("\n\n" + "=" * 60)
    log("  TASK 2: Cognitive Dynamic Load Scheduler")
    log("=" * 60)

    X_train_cog, y_train_cog, cog_medians = get_features(train_df, "cognitive_load")
    X_test_cog,  y_test_cog,  _            = get_features(test_df,  "cognitive_load", cog_medians)
    X_test_cog = X_test_cog.reindex(columns=X_train_cog.columns, fill_value=0)

    cog_results = []

    # RF baseline
    log("\n  [RF Baseline – loaded from previous run]")
    rf_pred_cog = rf_cog.predict(X_test_cog)
    classes_cog = sorted(y_test_cog.unique())
    y_bin_cog   = label_binarize(y_test_cog, classes=classes_cog)
    cog_results.append({
        "model":       "Random Forest",
        "accuracy":    round(accuracy_score(y_test_cog, rf_pred_cog), 4),
        "f1_weighted": round(f1_score(y_test_cog, rf_pred_cog, average="weighted"), 4),
        "f1_macro":    round(f1_score(y_test_cog, rf_pred_cog, average="macro"), 4),
        "roc_auc":     round(roc_auc_score(y_bin_cog, rf_cog.predict_proba(X_test_cog),
                             multi_class="ovr", average="weighted"), 4),
        "cv_f1_mean":  round(cross_val_score(rf_cog, X_test_cog, y_test_cog,
                             cv=StratifiedKFold(5,shuffle=True,random_state=42),
                             scoring="f1_weighted",n_jobs=-1).mean(), 4),
        "cv_f1_std":   round(cross_val_score(rf_cog, X_test_cog, y_test_cog,
                             cv=StratifiedKFold(5,shuffle=True,random_state=42),
                             scoring="f1_weighted",n_jobs=-1).std(), 4),
    })

    log("\n[3/4] Training new models for Cognitive Load…")
    for name, (est, pgrid) in build_models(n_classes=3).items():
        res = train_and_evaluate(name, est, pgrid,
                                 X_train_cog, y_train_cog,
                                 X_test_cog,  y_test_cog,
                                 ["Low","Medium","High"], "cognitive_load")
        cog_results.append(res)

    cog_df = pd.DataFrame(cog_results)[["model","accuracy","f1_weighted",
                                         "f1_macro","roc_auc",
                                         "cv_f1_mean","cv_f1_std"]]
    log("\n\n  ── Cognitive Load: Full Comparison ──")
    log(cog_df.to_string(index=False))
    cog_df.to_csv(os.path.join(MODELS, "comparison_cognitive_load.csv"), index=False)
    plot_comparison(cog_df, "Cognitive Dynamic Load Scheduler – Model Comparison", "cognitive_load")
    plot_cv_comparison(cog_df, "Cognitive Dynamic Load Scheduler", "cognitive_load")

    # ─────────────────────────────────────────────────────────────────────────
    # Grand summary
    # ─────────────────────────────────────────────────────────────────────────
    log("\n\n" + "=" * 60)
    log("  GRAND SUMMARY")
    log("=" * 60)
    log("\n  Perimenopause Risk:")
    log(pm_df.to_string(index=False))
    log("\n  Cognitive Load:")
    log(cog_df.to_string(index=False))

    # Best model per task
    best_pm  = pm_df.loc[pm_df["roc_auc"].idxmax(), "model"]
    best_cog = cog_df.loc[cog_df["roc_auc"].idxmax(), "model"]
    log(f"\n  🏆 Best model – Perimenopause Risk  : {best_pm}  (ROC-AUC={pm_df['roc_auc'].max():.4f})")
    log(f"  🏆 Best model – Cognitive Load      : {best_cog}  (ROC-AUC={cog_df['roc_auc'].max():.4f})")

    # Combined radar chart
    log("\n[4/4] Generating radar comparison chart…")
    plot_radar(pm_df, cog_df)

    with open(REPORT_PATH, "w") as f:
        f.write("\n".join(report_lines))
    log(f"\n📄 Report → {REPORT_PATH}")
    log("🎉 All done!")


def plot_radar(pm_df, cog_df):
    """Radar / spider chart comparing all models on both tasks."""
    metrics = ["accuracy","f1_weighted","f1_macro","roc_auc","cv_f1_mean"]
    labels  = ["Accuracy","F1 W","F1 M","ROC-AUC","CV F1"]
    models  = pm_df["model"].tolist()
    colors  = ["#4C72B0","#DD8452","#55A868","#C44E52"]
    N = len(metrics)
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]

    fig, axes = plt.subplots(1, 2, figsize=(14, 6),
                             subplot_kw=dict(polar=True))
    for ax, df, title in zip(axes, [pm_df, cog_df],
                             ["Perimenopause Risk", "Cognitive Load"]):
        for i, (model, color) in enumerate(zip(models, colors)):
            row    = df[df["model"] == model].iloc[0]
            vals   = [row[m] for m in metrics]
            vals  += vals[:1]
            ax.plot(angles, vals, "o-", linewidth=2, color=color, label=model)
            ax.fill(angles, vals, alpha=0.08, color=color)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(labels, fontsize=10)
        ax.set_ylim(0, 1)
        ax.set_title(title, fontsize=12, fontweight="bold", pad=15)
        ax.legend(loc="upper right", bbox_to_anchor=(1.35, 1.1), fontsize=8)

    plt.suptitle("Model Comparison – Radar Chart", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(MODELS, "radar_comparison.png"), dpi=150, bbox_inches="tight")
    plt.close()
    log("  Radar chart → models/radar_comparison.png")


if __name__ == "__main__":
    main()
