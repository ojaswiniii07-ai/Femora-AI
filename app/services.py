"""Project Femora - Service Layer.

Implements business logic for:
- Data processing and statistical transformations (Pandas, NumPy)
- Machine Learning model inference (PyTorch, TensorFlow, Scikit-Learn)
- Cryptographic hashing and symmetric encryption (Cryptography)
"""

import time
import base64
from typing import Dict, Any, List
import numpy as np
import pandas as pd
from cryptography.fernet import Fernet

from app.models import (
    DataSummaryResponse,
    PredictionResponse,
    EncryptResponse,
)


class DataService:
    """Service for handling dataset operations using pandas and numpy."""

    @staticmethod
    def summarize_dataset(records: List[Dict[str, Any]]) -> DataSummaryResponse:
        """Convert a list of dicts to DataFrame and generate descriptive statistics."""
        if not records:
            return DataSummaryResponse(
                row_count=0,
                column_count=0,
                columns=[],
                summary_stats={},
            )

        df = pd.DataFrame(records)
        numeric_df = df.select_dtypes(include=[np.number])
        summary = numeric_df.describe().to_dict() if not numeric_df.empty else {}

        return DataSummaryResponse(
            row_count=len(df),
            column_count=len(df.columns),
            columns=df.columns.tolist(),
            summary_stats=summary,
        )


class InferenceService:
    """Service for executing predictions across multiple ML backends."""

    @staticmethod
    def run_inference(model_name: str, features: List[float], framework: str = "torch") -> PredictionResponse:
        """Simulate or execute model inference pipeline."""
        start_time = time.perf_counter()
        arr = np.array(features, dtype=np.float32)

        # Baseline calculation / simulation for model scoring
        if framework.lower() == "torch":
            try:
                import torch
                tensor_input = torch.from_numpy(arr)
                output = torch.sigmoid(tensor_input).tolist()
            except ImportError:
                output = (1 / (1 + np.exp(-arr))).tolist()
        elif framework.lower() == "tensorflow":
            try:
                import tensorflow as tf
                tf_input = tf.convert_to_tensor(arr, dtype=tf.float32)
                output = tf.nn.softmax(tf_input).numpy().tolist()
            except ImportError:
                e_x = np.exp(arr - np.max(arr))
                output = (e_x / e_x.sum()).tolist()
        else:
            output = arr.tolist()

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        confidence = float(np.max(output)) if output else 0.0

        return PredictionResponse(
            model_name=model_name,
            framework=framework,
            prediction=output,
            execution_time_ms=round(elapsed_ms, 3),
            confidence_score=round(confidence, 4),
        )


class CryptoService:
    """Service providing symmetric cryptographic encryption and decryption."""

    @staticmethod
    def encrypt_payload(plaintext: str) -> EncryptResponse:
        """Encrypt plaintext payload using Fernet (AES-128-CBC + HMAC-SHA256)."""
        key = Fernet.generate_key()
        fernet = Fernet(key)
        encrypted_bytes = fernet.encrypt(plaintext.encode("utf-8"))

        return EncryptResponse(
            ciphertext_base64=encrypted_bytes.decode("utf-8"),
            key_base64=key.decode("utf-8"),
        )

    @staticmethod
    def decrypt_payload(ciphertext_base64: str, key_base64: str) -> str:
        """Decrypt ciphertext payload with provided Fernet key."""
        fernet = Fernet(key_base64.encode("utf-8"))
        decrypted_bytes = fernet.decrypt(ciphertext_base64.encode("utf-8"))
        return decrypted_bytes.decode("utf-8")
