"""Project Femora - Flagship AI Inference Engines Training Script.

Builds, trains, evaluates, and saves model weights for Project Femora's two flagship engines:
1. Cognitive Dynamic Load Scheduler (PyTorch GRU - 5-class capacity classifier)
2. Perimenopause Predictor (LightGBM Regressor - 6-month trend early transition score)

Outputs saved to /models/:
- models/cognitive_scheduler_gru.pt
- models/cognitive_scheduler_meta.json
- models/perimenopause_predictor_lgb.txt
- models/perimenopause_predictor_meta.json
"""

import json
import os
import sys
import ctypes
from pathlib import Path
import numpy as np
import pandas as pd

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

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import TensorDataset, DataLoader

import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, mean_squared_error, r2_score

# Ensure root workspace directory is in python path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from app.engines.scheduler_gru import CognitiveSchedulerGRU, COGNITIVE_WINDOWS
from app.engines.perimenopause_lgb import PERIMENOPAUSE_FEATURES


def generate_synthetic_gru_dataset(num_samples: int = 1500, seq_len: int = 7, num_features: int = 7, seed: int = 42):
    """Generate 7-day sequence data for 5 cognitive capacity windows."""
    rng = np.random.default_rng(seed)
    
    # Feature index mapping:
    # 0: hrv_rmssd_z, 1: sleep_hours_z, 2: deep_sleep_pct_z, 3: rem_sleep_pct_z, 4: temp_trough_c_z, 5: energy_level_z, 6: symptom_severity_z
    X = np.zeros((num_samples, seq_len, num_features), dtype=np.float32)
    y = np.zeros((num_samples,), dtype=np.int64)

    for i in range(num_samples):
        window_class = i % 5
        y[i] = window_class
        
        # Base sequence noise
        seq = rng.normal(0.0, 0.5, size=(seq_len, num_features)).astype(np.float32)
        
        if window_class == 0:  # Peak Energy
            seq[:, 0] += rng.uniform(1.2, 2.5)   # High HRV
            seq[:, 1] += rng.uniform(0.5, 1.5)   # Good sleep
            seq[:, 5] += rng.uniform(1.0, 2.2)   # High energy
            seq[:, 6] -= rng.uniform(0.5, 1.2)   # Low symptoms
        elif window_class == 1:  # High Focus
            seq[:, 0] += rng.uniform(0.5, 1.5)   # Moderate-high HRV
            seq[:, 2] += rng.uniform(0.8, 1.8)   # High deep sleep
            seq[:, 5] += rng.uniform(0.5, 1.5)   # Positive energy
        elif window_class == 2:  # Empathy / Meetings
            seq[:, 0] += rng.normal(0.0, 0.4)    # Balanced HRV
            seq[:, 3] += rng.uniform(0.5, 1.5)   # High REM sleep
            seq[:, 5] += rng.normal(0.0, 0.4)    # Normal energy
        elif window_class == 3:  # Low Energy
            seq[:, 0] -= rng.uniform(0.8, 1.8)   # Low HRV
            seq[:, 1] -= rng.uniform(0.8, 1.8)   # Sleep deficit
            seq[:, 5] -= rng.uniform(0.8, 1.8)   # Low energy
        elif window_class == 4:  # Full Rest
            seq[:, 0] -= rng.uniform(1.5, 2.8)   # Severely low HRV
            seq[:, 4] += rng.uniform(1.0, 2.5)   # Elevated temperature (luteal/fever)
            seq[:, 6] += rng.uniform(1.2, 2.5)   # High symptom severity
            
        X[i] = seq

    return X, y


def generate_synthetic_perimenopause_dataset(num_samples: int = 2000, seed: int = 42):
    """Generate 6-month historical trend metrics for early perimenopause prediction."""
    rng = np.random.default_rng(seed)

    age = rng.uniform(30.0, 55.0, size=num_samples)
    temp_std_6m = rng.uniform(0.1, 0.8, size=num_samples)
    hrv_drop_pct = rng.uniform(0.0, 45.0, size=num_samples)
    cycle_std_6m = rng.uniform(0.5, 8.0, size=num_samples)
    temp_mean_6m = rng.uniform(36.3, 36.9, size=num_samples) + (age - 30) * 0.005
    luteal_shift = rng.uniform(0.1, 0.55, size=num_samples)
    hrv_mean_6m = rng.uniform(30.0, 80.0, size=num_samples) - (age - 30) * 0.5
    symptom_mean_6m = rng.uniform(0.2, 6.5, size=num_samples)

    # Calculate synthetic ground truth early transition risk score [0.0, 1.0]
    risk_score = (
        0.35 * (temp_std_6m / 0.8) +
        0.25 * (hrv_drop_pct / 45.0) +
        0.25 * (cycle_std_6m / 8.0) +
        0.15 * np.clip((age - 35.0) / 18.0, 0, 1) +
        rng.normal(0.0, 0.03, size=num_samples)
    )
    risk_score = np.clip(risk_score, 0.0, 1.0)

    df = pd.DataFrame({
        "temp_trough_mean_6m": np.round(temp_mean_6m, 4),
        "temp_trough_std_6m": np.round(temp_std_6m, 4),
        "temp_luteal_shift_delta": np.round(luteal_shift, 4),
        "hrv_rmssd_mean_6m": np.round(hrv_mean_6m, 4),
        "hrv_drop_pct": np.round(hrv_drop_pct, 4),
        "cycle_length_std_6m": np.round(cycle_std_6m, 4),
        "symptom_severity_mean_6m": np.round(symptom_mean_6m, 4),
        "age_proxy": np.round(age, 1),
        "target_risk_score": np.round(risk_score, 4),
    })

    return df


def train_cognitive_scheduler_gru(models_dir: Path):
    print("\n" + "=" * 60)
    print(" ENGINE 1: Training Cognitive Dynamic Load Scheduler (PyTorch GRU)")
    print("=" * 60)

    X, y = generate_synthetic_gru_dataset(num_samples=1500, seed=42)
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    train_dataset = TensorDataset(torch.from_numpy(X_train), torch.from_numpy(y_train))
    val_dataset = TensorDataset(torch.from_numpy(X_val), torch.from_numpy(y_val))

    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)

    model = CognitiveSchedulerGRU(input_size=7, hidden_size=64, num_layers=2, num_classes=5, dropout=0.2)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001, weight_decay=1e-4)

    epochs = 20
    best_acc = 0.0

    for epoch in range(1, epochs + 1):
        model.train()
        total_loss = 0.0
        for batch_x, batch_y in train_loader:
            optimizer.zero_grad()
            outputs = model(batch_x)
            loss = criterion(outputs, batch_y)
            loss.backward()
            optimizer.step()
            total_loss += loss.item() * batch_x.size(0)

        train_loss = total_loss / len(train_dataset)

        # Validation
        model.eval()
        correct = 0
        with torch.no_grad():
            for batch_x, batch_y in val_loader:
                outputs = model(batch_x)
                preds = torch.argmax(outputs, dim=-1)
                correct += (preds == batch_y).sum().item()

        val_acc = correct / len(val_dataset)
        if val_acc > best_acc:
            best_acc = val_acc

        if epoch % 5 == 0 or epoch == epochs:
            print(f" Epoch [{epoch:02d}/{epochs:02d}] - Train Loss: {train_loss:.4f} | Val Accuracy: {val_acc * 100:.2f}%")

    # Save PyTorch weights
    model_path = models_dir / "cognitive_scheduler_gru.pt"
    torch.save(model.state_dict(), str(model_path))
    print(f" -> Saved GRU model weights to: {model_path}")

    # Save metadata
    meta_path = models_dir / "cognitive_scheduler_meta.json"
    meta = {
        "engine_name": "Cognitive Dynamic Load Scheduler",
        "framework": "PyTorch GRU",
        "version": "1.0.0",
        "input_sequence_length": 7,
        "num_features": 7,
        "classes": COGNITIVE_WINDOWS,
        "best_val_accuracy": round(best_acc, 4),
    }
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)
    print(f" -> Saved metadata to: {meta_path}")


def train_perimenopause_predictor_lgb(models_dir: Path):
    print("\n" + "=" * 60)
    print(" ENGINE 2: Training Perimenopause Predictor (LightGBM Regressor)")
    print("=" * 60)

    df = generate_synthetic_perimenopause_dataset(num_samples=2000, seed=42)
    X = df[PERIMENOPAUSE_FEATURES]
    y = df["target_risk_score"]

    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)

    train_data = lgb.Dataset(X_train, label=y_train)
    val_data = lgb.Dataset(X_val, label=y_val, reference=train_data)

    params = {
        "objective": "regression",
        "metric": "rmse",
        "learning_rate": 0.05,
        "num_leaves": 31,
        "max_depth": 5,
        "seed": 42,
        "verbose": -1,
    }

    model = lgb.train(
        params,
        train_data,
        num_boost_round=150,
        valid_sets=[val_data],
    )

    val_preds = model.predict(X_val)
    mse = mean_squared_error(y_val, val_preds)
    rmse = float(np.sqrt(mse))
    r2 = r2_score(y_val, val_preds)

    print(f" LightGBM Validation RMSE : {rmse:.4f}")
    print(f" LightGBM Validation R²   : {r2:.4f}")

    # Save LightGBM model booster
    model_path = models_dir / "perimenopause_predictor_lgb.txt"
    model.save_model(str(model_path))
    print(f" -> Saved LightGBM booster weights to: {model_path}")

    # Save metadata
    meta_path = models_dir / "perimenopause_predictor_meta.json"
    meta = {
        "engine_name": "Perimenopause Predictor",
        "framework": "LightGBM Regressor",
        "version": "1.0.0",
        "features": PERIMENOPAUSE_FEATURES,
        "val_rmse": round(rmse, 4),
        "val_r2": round(float(r2), 4),
    }
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)
    print(f" -> Saved metadata to: {meta_path}")


def main():
    print("=" * 70)
    print("       PROJECT FEMORA - FLAGSHIP ENGINE TRAINING PIPELINE")
    print("=" * 70)

    models_dir = root_dir / "models"
    os.makedirs(models_dir, exist_ok=True)

    # 1. Train Cognitive Dynamic Load Scheduler GRU
    train_cognitive_scheduler_gru(models_dir)

    # 2. Train Perimenopause Predictor LightGBM
    train_perimenopause_predictor_lgb(models_dir)

    print("\n" + "=" * 70)
    print("           FLAGSHIP ENGINES SUCCESSFULLY TRAINED & SAVED")
    print("=" * 70)


if __name__ == "__main__":
    main()
