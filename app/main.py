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
    """Detect available machine learning and computation frameworks."""
    frameworks: Dict[str, str] = {}

    for pkg in ["torch", "tensorflow", "sklearn", "pandas", "numpy", "lightgbm", "coremltools", "cryptography"]:
        try:
            module = __import__(pkg)
            version = getattr(module, "__version__", "unknown")
            frameworks[pkg] = version
        except ImportError:
            frameworks[pkg] = "not installed"

    return frameworks


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management."""
    logger.info("Initializing Project Femora backend services...")
    installed = detect_installed_frameworks()
    logger.info("Detected environment frameworks: %s", installed)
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
