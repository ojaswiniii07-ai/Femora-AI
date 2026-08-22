"""Project Femora - Domain and API Data Models.

Defines Pydantic schemas for request validation, response serialization,
and domain models across the Femora ML and data processing pipelines.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health check response schema."""
    status: str = Field(default="healthy", description="Current service health status")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="UTC timestamp of the check")
    version: str = Field(default="0.2.0", description="Application version")
    frameworks: Dict[str, str] = Field(
        default_factory=dict,
        description="Installed ML framework versions detected at runtime"
    )


class DataSummaryRequest(BaseModel):
    """Request payload for tabular data statistical summarization."""
    data: List[Dict[str, Any]] = Field(
        ...,
        description="List of record dictionaries representing tabular data",
        json_schema_extra={"example": [{"feature_a": 1.5, "feature_b": 10}, {"feature_a": 2.5, "feature_b": 20}]}
    )


class DataSummaryResponse(BaseModel):
    """Statistical summary response computed using pandas and numpy."""
    row_count: int
    column_count: int
    columns: List[str]
    summary_stats: Dict[str, Dict[str, Any]]


class PredictionRequest(BaseModel):
    """Payload for ML inference requests."""
    model_name: str = Field(..., description="Target model identifier", json_schema_extra={"example": "femora_v1"})
    features: List[float] = Field(..., description="Input feature vector", json_schema_extra={"example": [0.5, 1.2, -0.3, 4.0]})
    framework: str = Field(
        default="torch",
        description="Engine backend: 'torch', 'tensorflow', or 'sklearn'",
        json_schema_extra={"example": "torch"}
    )


class PredictionResponse(BaseModel):
    """ML inference response schema."""
    model_name: str
    framework: str
    prediction: List[float]
    execution_time_ms: float
    confidence_score: Optional[float] = None


class EncryptRequest(BaseModel):
    """Payload for cryptographic operations."""
    payload: str = Field(..., description="Plaintext string to encrypt")


class EncryptResponse(BaseModel):
    """Encrypted response."""
    ciphertext_base64: str
    key_base64: str
