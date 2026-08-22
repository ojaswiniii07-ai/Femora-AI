"""Unit & Integration Tests for Flagship Inference Engines."""

import os
from pathlib import Path
import numpy as np
import torch
import pytest

from app.engines.scheduler_gru import CognitiveSchedulerGRU, COGNITIVE_WINDOWS
from app.engines.perimenopause_lgb import PerimenopausePredictorLGB, PERIMENOPAUSE_FEATURES

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"


def test_cognitive_scheduler_gru_load_and_predict():
    """Verify PyTorch GRU model architecture and trained weights inference."""
    weights_path = MODELS_DIR / "cognitive_scheduler_gru.pt"
    assert weights_path.exists(), "GRU weights file missing!"

    model = CognitiveSchedulerGRU(input_size=7, hidden_size=64, num_layers=2, num_classes=5)
    model.load_state_dict(torch.load(str(weights_path)))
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
    assert res["window"] in COGNITIVE_WINDOWS
    assert 0.0 <= res["confidence"] <= 1.0
    assert len(res["probabilities"]) == 5


def test_perimenopause_predictor_lgb_load_and_predict():
    """Verify LightGBM booster model loading and risk score prediction."""
    booster_path = MODELS_DIR / "perimenopause_predictor_lgb.txt"
    assert booster_path.exists(), "LightGBM booster file missing!"

    predictor = PerimenopausePredictorLGB()
    predictor.load_model(str(booster_path))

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
