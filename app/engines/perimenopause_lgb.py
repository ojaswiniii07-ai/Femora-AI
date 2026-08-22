"""Perimenopause Predictor — LightGBM Regressor Engine.

Predicts early perimenopause transition probability score (0.0 to 1.0)
years prior to clinical detection by evaluating 6-month trends in:
- Nocturnal body temperature variance (std-dev)
- HRV drop percentage
- Infradian cycle length irregularity
- Average symptom severity burden
"""

import os
import sys
import ctypes
from typing import Dict, List, Optional, Union
import numpy as np

# Ensure Windows OpenMP runtime (vcomp140.dll) loaded from scikit-learn bundle
try:
    venv_dir = os.path.dirname(os.path.dirname(sys.executable))
    vcomp_path = os.path.join(venv_dir, "Lib", "site-packages", "sklearn", ".libs", "vcomp140.dll")
    if os.path.exists(vcomp_path):
        ctypes.CDLL(vcomp_path)
    sklearn_libs = os.path.join(venv_dir, "Lib", "site-packages", "sklearn", ".libs")
    if os.path.exists(sklearn_libs) and hasattr(os, "add_dll_directory"):
        os.add_dll_directory(sklearn_libs)
except Exception:
    pass

import lightgbm as lgb

PERIMENOPAUSE_FEATURES: List[str] = [
    "temp_trough_mean_6m",
    "temp_trough_std_6m",
    "temp_luteal_shift_delta",
    "hrv_rmssd_mean_6m",
    "hrv_drop_pct",
    "cycle_length_std_6m",
    "symptom_severity_mean_6m",
    "age_proxy",
]


class PerimenopausePredictorLGB:
    """LightGBM wrapper for perimenopause early transition risk prediction."""

    def __init__(self, model: Optional[lgb.Booster] = None) -> None:
        self.model = model

    def load_model(self, model_file: str) -> None:
        """Load trained LightGBM Booster from file."""
        self.model = lgb.Booster(model_file=model_file)

    def save_model(self, model_file: str) -> None:
        """Save trained LightGBM Booster to file."""
        if self.model is None:
            raise ValueError("No model trained to save!")
        self.model.save_model(model_file)

    def predict_transition_risk(
        self,
        features: Dict[str, float],
    ) -> Dict[str, Union[float, str, Dict[str, float]]]:
        """Predict perimenopause transition probability score (0.0 to 1.0)."""
        if self.model is None:
            raise ValueError("Model has not been loaded or trained!")

        feat_vector = np.array([
            [features.get(fname, 0.0) for fname in PERIMENOPAUSE_FEATURES]
        ], dtype=np.float32)

        raw_pred = self.model.predict(feat_vector)[0]
        prob_score = round(float(np.clip(raw_pred, 0.0, 1.0)), 4)

        if prob_score >= 0.70:
            category = "High Transition Probability (Sub-clinical Onset)"
        elif prob_score >= 0.40:
            category = "Moderate Transition Probability (Early Fluctuations)"
        else:
            category = "Low Transition Probability (Stable Infradian Rhythm)"

        return {
            "transition_probability": prob_score,
            "risk_category": category,
            "feature_contributions": {
                fname: round(float(val), 4) for fname, val in zip(PERIMENOPAUSE_FEATURES, feat_vector[0])
            },
        }
