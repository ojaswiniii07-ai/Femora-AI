"""Unit & Integration Tests for Flagship Inference Engines."""

import os
from pathlib import Path
import numpy as np
import pytest

from app.engines.scheduler_gru import CognitiveSchedulerGRU, COGNITIVE_WINDOWS
from app.engines.perimenopause_lgb import PerimenopausePredictorLGB, PERIMENOPAUSE_FEATURES

MODELS_DIR = Path(__file__).resolve().parent.parent / "04_models"


def test_cognitive_scheduler_gru_load_and_predict():
    """Verify XGBoost wrapper model loading and prediction scheduler."""
    weights_path = MODELS_DIR / "cognitive_load_xgboost.joblib"
    assert weights_path.exists(), "XGBoost weights file missing!"

    model = CognitiveSchedulerGRU(model_path=str(weights_path))
    model.eval()

    # Peak energy sequence test
    seq = np.array([
        [1.8, 1.0, 0.8, 0.5, -0.2, 1.5, -0.8],
        [1.9, 1.2, 0.9, 0.6, -0.1, 1.6, -0.9],
        [2.0, 1.1, 1.0, 0.5, -0.2, 1.7, -1.0],
        [1.7, 1.0, 0.7, 0.4, -0.1, 1.4, -0.7],
        [1.9, 1.3, 0.9, 0.6, -0.2, 1.6, -0.8],
        [2.1, 1.2, 1.1, 0.7, -0.3, 1.8, -1.0],
        [2.0, 1.1, 1.0, 0.5, -0.2, 1.7, -0.9],
    ], dtype=np.float32)

    res = model.predict_window(seq)
    assert res["window"] in ["Peak Energy", "High Focus", "Empathy/Meetings", "Low Energy", "Full Rest"]
    assert 0.0 <= res["confidence"] <= 1.0
    assert len(res["probabilities"]) == 5


def test_perimenopause_predictor_lgb_load_and_predict():
    """Verify XGBoost classifier model loading and risk score prediction."""
    booster_path = MODELS_DIR / "perimenopause_xgboost.joblib"
    assert booster_path.exists(), "XGBoost classifier file missing!"

    predictor = PerimenopausePredictorLGB(model_path=str(booster_path))

    sample_features = {
        "temp_trough_mean_6m": 36.65,
        "temp_trough_std_6m": 0.62,
        "temp_luteal_shift_delta": 0.35,
        "hrv_rmssd_mean_6m": 42.0,
        "hrv_drop_pct": 32.5,
        "cycle_length_std_6m": 5.4,
        "symptom_severity_mean_6m": 4.2,
        "age_proxy": 46.5,
    }

    result = predictor.predict_transition_risk(sample_features)
    assert "transition_probability" in result
    assert 0.0 <= result["transition_probability"] <= 1.0
    assert "risk_category" in result
