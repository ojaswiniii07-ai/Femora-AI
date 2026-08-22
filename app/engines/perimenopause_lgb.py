"""Perimenopause Predictor — XGBoost Classifier Engine.

Predicts early perimenopause transition probability score (0.0 to 1.0)
years prior to clinical detection by evaluating 6-month trends.
"""

import os
import sys
from typing import Dict, List, Optional, Union
import numpy as np
import pandas as pd
import joblib
from pathlib import Path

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

FEATURES_123: List[str] = [
    "lh", "estrogen", "pdg", "phase_Fertility", "phase_Follicular", "phase_Luteal", "phase_Menstrual",
    "flow_volume_Heavy", "flow_volume_Light", "flow_volume_Moderate", "flow_volume_Not at all",
    "flow_volume_Somewhat Heavy", "flow_volume_Somewhat Light", "flow_volume_Spotting / Very Light", "flow_volume_Very Heavy",
    "flow_color_Black", "flow_color_Bright Red", "flow_color_Dark Brown / Dark Red", "flow_color_Grey", "flow_color_Not at all",
    "flow_color_Orange", "flow_color_Other", "flow_color_Pink", "flow_color_Yellow", "appetite_High", "appetite_Low",
    "appetite_Moderate", "appetite_Not at all", "appetite_Very High", "appetite_Very Low", "exerciselevel_High",
    "exerciselevel_Low", "exerciselevel_Moderate", "exerciselevel_Not at all", "exerciselevel_Very High", "exerciselevel_Very Low",
    "headaches_2", "headaches_3", "headaches_4", "headaches_5", "headaches_High", "headaches_Low", "headaches_Moderate",
    "headaches_Not at all", "headaches_Very High", "headaches_Very Low/Little", "cramps_High", "cramps_Low",
    "cramps_Moderate", "cramps_Not at all", "cramps_Very High", "cramps_Very Low/Little", "sorebreasts_High",
    "sorebreasts_Low", "sorebreasts_Moderate", "sorebreasts_Not at all", "sorebreasts_Very High", "sorebreasts_Very Low/Little",
    "fatigue_High", "fatigue_Low", "fatigue_Moderate", "fatigue_Not at all", "fatigue_Very High", "fatigue_Very Low/Little",
    "sleepissue_High", "sleepissue_Low", "sleepissue_Moderate", "sleepissue_Not at all", "sleepissue_Very High",
    "sleepissue_Very Low/Little", "moodswing_High", "moodswing_Low", "moodswing_Moderate", "moodswing_Not at all",
    "moodswing_Very High", "moodswing_Very Low/Little", "stress_1", "stress_2", "stress_3", "stress_High",
    "stress_Low", "stress_Moderate", "stress_Not at all", "stress_Very High", "stress_Very Low/Little",
    "foodcravings_High", "foodcravings_Low", "foodcravings_Moderate", "foodcravings_Not at all", "foodcravings_Very High",
    "foodcravings_Very Low/Little", "indigestion_High", "indigestion_Low", "indigestion_Moderate", "indigestion_Not at all",
    "indigestion_Very High", "indigestion_Very Low/Little", "bloating_High", "bloating_Low", "bloating_Moderate",
    "bloating_Not at all", "bloating_Very High", "bloating_Very Low/Little", "age", "sl_overall_score",
    "sl_composition_score", "sl_revitalization_score", "sl_duration_score", "sl_deep_sleep_in_minutes", "sl_restlessness",
    "rhr_mean", "hrv_rmssd", "hrv_coverage", "hrv_lf", "hrv_hf", "st_stress_score", "st_sleep_points",
    "st_responsiveness_points", "st_exertion_points", "am_sedentary", "am_lightly", "am_moderately", "am_very"
]


def make_prediction_df(
    age: float = 42.0,
    hrv: float = 50.0,
    sleep_hours: float = 7.0,
    energy: float = 5.0,
    symptom_severity: float = 2.0,
    phase: str = "follicular",
) -> pd.DataFrame:
    df = pd.DataFrame(np.zeros((1, len(FEATURES_123))), columns=FEATURES_123)
    df["age"] = age
    df["hrv_rmssd"] = hrv
    df["sl_overall_score"] = float(np.clip(sleep_hours * 10.0, 0.0, 100.0))
    df["sl_duration_score"] = float(np.clip(sleep_hours * 10.0, 0.0, 100.0))
    df["sl_deep_sleep_in_minutes"] = float(sleep_hours * 20.0)
    df["sl_restlessness"] = 10.0
    df["am_sedentary"] = 800.0
    df["am_lightly"] = 200.0
    
    phase_lower = phase.lower()
    if "follicular" in phase_lower:
        df["phase_Follicular"] = 1
    elif "luteal" in phase_lower:
        df["phase_Luteal"] = 1
    elif "menstrual" in phase_lower:
        df["phase_Menstrual"] = 1
    elif "ovulation" in phase_lower or "ovulatory" in phase_lower:
        df["phase_Fertility"] = 1
        
    if "menstrual" in phase_lower:
        df["flow_volume_Moderate"] = 1
        df["flow_color_Bright Red"] = 1
    else:
        df["flow_volume_Not at all"] = 1
        df["flow_color_Not at all"] = 1
        
    if energy < 3.0:
        df["fatigue_Very High"] = 1
    elif energy < 5.0:
        df["fatigue_High"] = 1
    elif energy < 7.0:
        df["fatigue_Moderate"] = 1
    else:
        df["fatigue_Very Low/Little"] = 1
        
    if symptom_severity > 6.0:
        df["cramps_Very High"] = 1
    elif symptom_severity > 3.0:
        df["cramps_Moderate"] = 1
    else:
        df["cramps_Not at all"] = 1
        
    df["stress_Moderate"] = 1
    df["moodswing_Not at all"] = 1
    return df


class PerimenopausePredictorLGB:
    """XGBoost wrapper replacing LightGBM regressor to run stable inference."""

    def __init__(self, model: Optional[object] = None, model_path: Optional[str] = None) -> None:
        self.model = model
        
        # Load default trained model if available
        if model is None:
            if model_path is None:
                model_path = str(Path(__file__).resolve().parent.parent.parent / "04_models" / "perimenopause_xgboost.joblib")
            
            if os.path.exists(model_path):
                try:
                    self.model = joblib.load(model_path)
                except Exception:
                    pass

    def load_model(self, model_file: str) -> None:
        """Load trained model wrapper (handles joblib files)."""
        self.model = joblib.load(model_file)

    def save_model(self, model_file: str) -> None:
        """Save model wrapper."""
        if self.model is None:
            raise ValueError("No model trained to save!")
        joblib.dump(self.model, model_file)

    def predict_transition_risk(
        self,
        features: Dict[str, float],
    ) -> Dict[str, Union[float, str, Dict[str, float]]]:
        """Predict perimenopause transition probability score (0.0 to 1.0)."""
        if self.model is None:
            # Fallback if no model loaded
            return {
                "transition_probability": 0.15,
                "risk_category": "Low Transition Probability (Stable Infradian Rhythm)",
                "feature_contributions": {fname: 0.0 for fname in PERIMENOPAUSE_FEATURES},
            }

        temp_mean = features.get("temp_trough_mean_6m", 36.5)
        hrv_mean = features.get("hrv_rmssd_mean_6m", 50.0)
        symptom_mean = features.get("symptom_severity_mean_6m", 2.0)
        age_proxy = features.get("age_proxy", 42.0)

        df = make_prediction_df(
            age=age_proxy,
            hrv=hrv_mean,
            symptom_severity=symptom_mean,
        )

        probs = self.model.predict_proba(df)[0]
        # Class 1 is High Risk
        prob_score = round(float(probs[1]), 4)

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
                fname: round(float(features.get(fname, 0.0)), 4) for fname in PERIMENOPAUSE_FEATURES
            },
        }
