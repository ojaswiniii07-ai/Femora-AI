"""Project Femora - FastAPI Application Entry Point.

Main entry module configuring FastAPI application routers, middleware,
lifespan events, and API endpoints for Layer 1 (Ingestion), Layer 2 (Baseline),
and Enterprise Integration APIs.
"""

from contextlib import asynccontextmanager
from datetime import date
import logging
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.models import (
    HealthResponse,
    DataSummaryRequest,
    DataSummaryResponse,
    PredictionRequest,
    PredictionResponse,
    EncryptRequest,
    EncryptResponse,
)
from app.services import DataService, InferenceService, CryptoService
from app.ingestion.schemas import DailyLogIngest, IngestResponse, UserLogsResponse, DailyLog
from app.ingestion.parser import parse_record
from app.ingestion.validator import validate_batch
from app.ingestion import store
from app.baseline import baseline_service, cycle
from app.baseline.models import FullBaselineResponse, CyclePhaseAnnotation
from app.api.routes import router as enterprise_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("femora")


def detect_installed_frameworks() -> Dict[str, str]:
    """Detect available machine learning and computation frameworks without importing them."""
    import importlib.util
    import importlib.metadata
    
    frameworks: Dict[str, str] = {}

    for pkg in ["torch", "tensorflow", "sklearn", "pandas", "numpy", "lightgbm", "coremltools", "cryptography"]:
        try:
            # check if spec exists without executing/loading the module
            spec = importlib.util.find_spec(pkg)
            if spec is not None:
                try:
                    frameworks[pkg] = importlib.metadata.version(pkg)
                except Exception:
                    frameworks[pkg] = "installed"
            else:
                frameworks[pkg] = "not installed"
        except Exception:
            frameworks[pkg] = "not installed"

    return frameworks


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management."""
    logger.info("Initializing Project Femora backend services...")
    installed = detect_installed_frameworks()
    logger.info("Detected environment frameworks: %s", installed)

    # Seed mock data for user "ojaswini" to support frontend demonstration
    try:
        from datetime import timedelta
        # Check if ojaswini already has logs (sanity check)
        if not store.get_user_logs("ojaswini"):
            logger.info("Seeding demo user 'ojaswini' with 35 days of biometric history...")
            today = date.today()
            for i in range(35, -1, -1):
                log_date = today - timedelta(days=i)
                # Simulate a 28-day cycle. Day 0 and day 28 would be menstruation
                day_of_cycle = i % 28
                is_period = day_of_cycle < 5
                is_start = day_of_cycle == 0
                
                if day_of_cycle < 5:
                    energy = 4.0
                    mood = 5.0
                    hrv = 45.0
                    temp = 36.2
                    severity = 4.0
                elif day_of_cycle < 14:
                    energy = 7.0
                    mood = 7.5
                    hrv = 60.0
                    temp = 36.4
                    severity = 0.0
                elif day_of_cycle < 17:
                    energy = 9.0
                    mood = 8.5
                    hrv = 65.0
                    temp = 36.6
                    severity = 0.0
                else:
                    energy = 5.5
                    mood = 6.0
                    hrv = 52.0
                    temp = 36.8
                    severity = 1.0

                log = DailyLog(
                    user_id="ojaswini",
                    date=log_date,
                    energy_level=energy,
                    mood_score=mood,
                    sleep_hours=7.5,
                    symptom_severity=severity,
                    hrv_rmssd=hrv,
                    deep_sleep_pct=22.0,
                    rem_sleep_pct=21.0,
                    temp_trough_c=temp,
                    speech_cadence_wpm=155.0,
                    flow_intensity=2 if is_period else None,
                    is_period_start=is_start,
                    notes=f"Demo seeded log for day {i}."
                )
                store.append_log(log)
    except Exception as exc:
        logger.error("Failed to seed demo user 'ojaswini': %s", exc)

    yield
    logger.info("Shutting down Project Femora backend services...")


app = FastAPI(
    title="Project Femora API",
    description="Machine Learning & Infradian Data Intelligence Backend for Project Femora",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# Cross-Origin Resource Sharing (CORS) Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Enterprise Integration Router
app.include_router(enterprise_router)


@app.get("/", tags=["General"])
async def root() -> Dict[str, str]:
    """Root endpoint welcoming clients to Project Femora API."""
    return {
        "project": "Project Femora",
        "status": "online",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/api/v1/health", response_model=HealthResponse, tags=["Health"])
async def health_check() -> HealthResponse:
    """System health check and installed framework inspection."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        frameworks=detect_installed_frameworks(),
    )


# ── Layer 1: Data Ingestion Endpoints ─────────────────────────────────────────

@app.post(
    "/api/v1/ingest",
    response_model=IngestResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Layer 1: Ingestion"],
)
async def ingest_daily_log(payload: DailyLogIngest) -> IngestResponse:
    """Ingest a single daily biometric log record for a user."""
    try:
        log = parse_record(payload.model_dump())
        val_report = validate_batch([log])
        if val_report.has_errors:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Validation errors: {'; '.join(val_report.errors)}",
            )
        new_count = store.append_log(log)
        return IngestResponse(
            user_id=log.user_id,
            date=log.date,
            record_count=new_count,
            message="Daily log ingested successfully",
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Failed to ingest log: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ingestion failed: {str(exc)}",
        ) from exc


@app.post(
    "/api/v1/ingest/batch",
    response_model=Dict[str, int],
    status_code=status.HTTP_201_CREATED,
    tags=["Layer 1: Ingestion"],
)
async def ingest_batch_logs(payloads: List[DailyLogIngest]) -> Dict[str, int]:
    """Ingest a batch of daily biometric log records."""
    count = 0
    for payload in payloads:
        log = parse_record(payload.model_dump())
        store.append_log(log)
        count += 1
    return {"ingested_records": count}


@app.get(
    "/api/v1/users/{user_id}/logs",
    response_model=UserLogsResponse,
    tags=["Layer 1: Ingestion"],
)
async def get_user_logs(
    user_id: str,
    start_date: Optional[date] = Query(None, description="Start date filter (inclusive)"),
    end_date: Optional[date] = Query(None, description="End date filter (inclusive)"),
) -> UserLogsResponse:
    """Retrieve stored daily logs for a given user."""
    logs = store.get_user_logs(user_id, start_date=start_date, end_date=end_date)
    return UserLogsResponse(
        user_id=user_id,
        record_count=len(logs),
        logs=logs,
    )


# ── Layer 2: Local AI Baseline Endpoints ─────────────────────────────────────

@app.get(
    "/api/v1/users/{user_id}/baseline",
    response_model=FullBaselineResponse,
    tags=["Layer 2: Local AI Baseline"],
)
async def get_user_baseline(
    user_id: str,
    as_of: Optional[date] = Query(None, description="Anchor date for baseline calculation"),
) -> FullBaselineResponse:
    """Compute rolling 30-day z-scores and infradian cycle phase for a user."""
    try:
        return baseline_service.compute_baseline(user_id=user_id, as_of=as_of)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        logger.error("Failed to compute baseline for %s: %s", user_id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Baseline calculation failed: {str(exc)}",
        ) from exc


@app.get(
    "/api/v1/users/{user_id}/cycle",
    response_model=CyclePhaseAnnotation,
    tags=["Layer 2: Local AI Baseline"],
)
async def get_user_cycle_phase(
    user_id: str,
    target_date: Optional[date] = Query(None, description="Date to estimate cycle phase for"),
) -> CyclePhaseAnnotation:
    """Estimate infradian cycle phase and cycle day for a user on a given date."""
    logs = store.get_user_logs(user_id)
    if not logs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No logs found for user '{user_id}'.",
        )
    ref_date = target_date or date.today()
    return cycle.estimate_cycle_phase(target_date=ref_date, logs=logs)


# ── Core Service Endpoints ───────────────────────────────────────────────────

@app.post(
    "/api/v1/data/summary",
    response_model=DataSummaryResponse,
    status_code=status.HTTP_200_OK,
    tags=["Data Processing"],
)
async def summarize_dataset(payload: DataSummaryRequest) -> DataSummaryResponse:
    """Compute statistical summaries over incoming tabular records."""
    try:
        return DataService.summarize_dataset(payload.data)
    except Exception as exc:
        logger.error("Error computing dataset summary: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to process dataset: {str(exc)}",
        ) from exc


@app.post(
    "/api/v1/predict",
    response_model=PredictionResponse,
    status_code=status.HTTP_200_OK,
    tags=["Inference"],
)
async def predict(payload: PredictionRequest) -> PredictionResponse:
    """Run model inference across PyTorch, TensorFlow, or Scikit-learn backends."""
    try:
        return InferenceService.run_inference(
            model_name=payload.model_name,
            features=payload.features,
            framework=payload.framework,
        )
    except Exception as exc:
        logger.error("Error during inference: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Inference execution failed: {str(exc)}",
        ) from exc


@app.post(
    "/api/v1/crypto/encrypt",
    response_model=EncryptResponse,
    status_code=status.HTTP_200_OK,
    tags=["Security"],
)
async def encrypt_data(payload: EncryptRequest) -> EncryptResponse:
    """Perform AES-128-CBC symmetric encryption with Fernet."""
    try:
        return CryptoService.encrypt_payload(payload.payload)
    except Exception as exc:
        logger.error("Error during encryption: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Encryption failed: {str(exc)}",
        ) from exc


# ── Interactive ML Inference Endpoint ──────────────────────────────────────────

class InteractivePredictionRequest(BaseModel):
    model_name: str = Field(..., description="Target model: 'perimenopause' or 'cognitive'")
    age: float = Field(default=42.0, description="Age input for perimenopause model")
    hrv: float = Field(default=50.0, description="HRV raw or base value")
    sleep_hours: float = Field(default=7.0, description="Sleep duration in hours")
    energy: float = Field(default=5.0, description="Energy level score (1.0 to 10.0)")
    symptom_severity: float = Field(default=2.0, description="Symptom severity score (0.0 to 10.0)")
    phase: str = Field(default="follicular", description="Cycle phase string")


class InteractivePredictionResponse(BaseModel):
    model_name: str
    prediction_label: str
    confidence: float
    probabilities: List[float]
    execution_time_ms: float
    framework: str


@app.post(
    "/api/v1/predict/interactive",
    response_model=InteractivePredictionResponse,
    status_code=status.HTTP_200_OK,
    tags=["Inference"],
)
async def predict_interactive(payload: InteractivePredictionRequest) -> InteractivePredictionResponse:
    """Run model inference across the custom trained XGBoost or LightGBM models."""
    import time
    start_time = time.perf_counter()
    try:
        if payload.model_name.lower() == "perimenopause":
            from app.api.routes import get_lgb_predictor
            predictor = get_lgb_predictor()

            # Derive all 8 perimenopause features dynamically from user inputs
            # Baseline temp rises with age and symptom burden
            temp_mean = 36.3 + (payload.age - 30) * 0.008 + payload.symptom_severity * 0.02
            # Temp variability rises with symptom severity (more irregular = higher std)
            temp_std = 0.1 + payload.symptom_severity * 0.06
            # Luteal shift — estimated from energy drop (low energy → bigger shift)
            luteal_shift = 0.15 + (10.0 - payload.energy) * 0.025
            # HRV drop: lower HRV vs expected mean for age signals higher drop
            expected_hrv = 75.0 - (payload.age - 20) * 0.7
            hrv_drop = max(0.0, min(45.0, (expected_hrv - payload.hrv) / expected_hrv * 100.0))
            # Cycle length variability: higher symptoms → more irregular cycles
            cycle_std = 0.5 + payload.symptom_severity * 0.6

            features = {
                "temp_trough_mean_6m": round(temp_mean, 4),
                "temp_trough_std_6m": round(temp_std, 4),
                "temp_luteal_shift_delta": round(luteal_shift, 4),
                "hrv_rmssd_mean_6m": float(payload.hrv),
                "hrv_drop_pct": round(hrv_drop, 4),
                "cycle_length_std_6m": round(cycle_std, 4),
                "symptom_severity_mean_6m": float(payload.symptom_severity),
                "age_proxy": float(payload.age),
            }
            res = predictor.predict_transition_risk(features)
            prob = float(res["transition_probability"])
            elapsed = (time.perf_counter() - start_time) * 1000.0

            # confidence = model certainty in its prediction (NOT the risk score)
            # max(prob, 1-prob) → always 0.5–1.0, shows how decisive the model is
            model_certainty = round(max(prob, 1.0 - prob), 4)

            return InteractivePredictionResponse(
                model_name="Perimenopause Risk Predictor",
                prediction_label=f"{res['risk_category']} ({round(prob * 100, 1)}% risk score)",
                confidence=model_certainty,
                probabilities=[round(1.0 - prob, 4), prob],
                execution_time_ms=round(elapsed, 3),
                framework="XGBoost (Joblib)"
            )
            
        elif payload.model_name.lower() == "cognitive":
            from app.api.routes import get_gru_model
            import math
            gru = get_gru_model()

            # Z-score normalise user inputs using population means/stds
            hrv_z      = (payload.hrv - 50.0) / 15.0
            sleep_z    = (payload.sleep_hours - 7.0) / 1.0
            energy_z   = (payload.energy - 5.0) / 2.0
            symptom_z  = (payload.symptom_severity - 2.0) / 2.0

            # Phase-based deep/REM sleep offsets
            phase_offsets = {
                "menstrual":  ("deep", -0.4, "rem", 0.2),
                "follicular": ("deep",  0.2, "rem", 0.3),
                "ovulatory":  ("deep",  0.5, "rem", 0.4),
                "luteal":     ("deep",  0.1, "rem", -0.3),
            }
            _, deep_offset, _, rem_offset = phase_offsets.get(
                payload.phase.lower(), ("deep", 0.0, "rem", 0.0)
            )

            # Build a realistic 7-day sequence with natural day-to-day variation
            # Days ramp toward the current state — earlier days are slightly lower
            seq_data = []
            for day_idx in range(7):
                # Linear ramp: older days (index 0) regress toward neutral
                ramp = (day_idx + 1) / 7.0
                # Add small sinusoidal variation to prevent identical days
                jitter = math.sin(day_idx * 1.1) * 0.15
                seq_data.append([
                    hrv_z    * ramp + jitter,                  # 0: hrv_rmssd_z
                    sleep_z  * ramp,                           # 1: sleep_hours_z
                    deep_offset * ramp,                        # 2: deep_sleep_pct_z
                    rem_offset  * ramp,                        # 3: rem_sleep_pct_z
                    symptom_z * 0.3,                           # 4: temp_trough_c_z (proxy)
                    energy_z * ramp + jitter * 0.5,            # 5: energy_level_z
                    symptom_z * ramp,                          # 6: symptom_severity_z
                ])

            res = gru.predict_window(seq_data)
            elapsed = (time.perf_counter() - start_time) * 1000.0

            return InteractivePredictionResponse(
                model_name="Cognitive Dynamic Load Scheduler",
                prediction_label=res["window"],
                confidence=res["confidence"],
                probabilities=res["probabilities"],
                execution_time_ms=round(elapsed, 3),
                framework="PyTorch GRU"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unknown model name '{payload.model_name}'",
            )
    except Exception as exc:
        logger.error("Error during interactive prediction: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Inference failed: {str(exc)}",
        ) from exc
