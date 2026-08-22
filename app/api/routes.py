"""Enterprise API Routes for Project Femora.

Implements privacy-first endpoints for:
- POST /api/v1/sync : Sanitized wearable sync & cognitive capacity inference
- POST /api/v1/calendar-recommendation : Bio-rhythmic calendar scheduling guidance
- GET /api/v1/perimenopause-score/{user_id} : Sanitized 6-month transition risk percentage
"""

from datetime import date
import logging
from typing import Dict, List, Optional
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.ingestion.schemas import DailyLogIngest, DailyLog
from app.ingestion import store, parser
from app.baseline import zscore, cycle
from app.engines.scheduler_gru import CognitiveSchedulerGRU, COGNITIVE_WINDOWS
from app.engines.perimenopause_lgb import PerimenopausePredictorLGB
import numpy as np
import torch
from pathlib import Path

logger = logging.getLogger("femora.api.routes")
router = APIRouter(prefix="/api/v1", tags=["Enterprise Integration"])

MODELS_DIR = Path(__file__).resolve().parent.parent.parent / "models"

# ── Singleton Model Managers ──────────────────────────────────────────────────
_gru_model: Optional[CognitiveSchedulerGRU] = None
_lgb_predictor: Optional[PerimenopausePredictorLGB] = None


def get_gru_model() -> CognitiveSchedulerGRU:
    """Lazy load PyTorch GRU model."""
    global _gru_model
    if _gru_model is None:
        model = CognitiveSchedulerGRU(input_size=7, hidden_size=64, num_layers=2, num_classes=5)
        weights_path = MODELS_DIR / "cognitive_scheduler_gru.pt"
        if weights_path.exists():
            model.load_state_dict(torch.load(str(weights_path)))
            logger.info("Loaded PyTorch GRU model weights from %s", weights_path)
        else:
            logger.warning("PyTorch GRU weights file not found at %s! Using initialized weights.", weights_path)
        model.eval()
        _gru_model = model
    return _gru_model


def get_lgb_predictor() -> PerimenopausePredictorLGB:
    """Lazy load LightGBM predictor."""
    global _lgb_predictor
    if _lgb_predictor is None:
        predictor = PerimenopausePredictorLGB()
        booster_path = MODELS_DIR / "perimenopause_predictor_lgb.txt"
        if booster_path.exists():
            predictor.load_model(str(booster_path))
            logger.info("Loaded LightGBM booster from %s", booster_path)
        else:
            logger.warning("LightGBM booster file not found at %s!", booster_path)
        _lgb_predictor = predictor
    return _lgb_predictor


# ── Schemas for Enterprise Integration Endpoints ──────────────────────────────

class SyncRequest(BaseModel):
    """Payload for local wearable data synchronization."""
    user_id: str
    log: DailyLogIngest


class SyncSanitizedResponse(BaseModel):
    """Privacy-first response returning ONLY sanitized labels and zero raw biometrics."""
    user_id: str
    sync_date: date
    cognitive_window: str = Field(description="Inferred capacity window: Peak Energy, High Focus, Empathy/Meetings, Low Energy, Full Rest")
    cognitive_confidence: float = Field(description="Model prediction confidence score")
    infradian_phase: str = Field(description="Current infradian cycle phase: menstrual, follicular, ovulatory, luteal")
    infradian_cycle_day: Optional[int] = Field(description="1-indexed day in the infradian cycle")
    sanitized_status: str = Field(description="Human-readable privacy-sanitized status message")


class CalendarRecommendationRequest(BaseModel):
    """Request for biological calendar event scheduling recommendation."""
    user_id: str
    event_title: str = Field(..., description="Title or description of the requested meeting/event")
    event_type: str = Field(
        ...,
        description="Event classification: 'negotiation', 'strategy', 'collaboration', 'deep_work', 'social', 'rest'",
        json_schema_extra={"example": "negotiation"}
    )
    target_date_range_days: int = Field(default=14, ge=1, le=60)


class CalendarRecommendationResponse(BaseModel):
    """Response containing bio-rhythmic calendar recommendation label."""
    user_id: str
    event_title: str
    event_action: str = Field(
        description="Recommended action label, e.g. 'Schedule Negotiations during High-Empathy Phase'",
        json_schema_extra={"example": "Schedule Negotiations during High-Empathy Phase"}
    )
    optimal_phase: str
    cognitive_capacity_match: str
    recommendation_summary: str


class PerimenopauseScoreResponse(BaseModel):
    """Privacy-safe perimenopause risk percentage response."""
    user_id: str
    transition_risk_percentage: float = Field(description="Predicted perimenopause transition risk score (0.0% to 100.0%)")
    risk_category: str = Field(description="Qualitative transition risk category")
    guidance_summary: str = Field(description="Actionable, non-diagnostic wellness guidance")


# ── Enterprise Endpoints ──────────────────────────────────────────────────────

@router.post(
    "/sync",
    response_model=SyncSanitizedResponse,
    status_code=status.HTTP_200_OK,
    summary="Synchronize wearable log and return sanitized labels",
)
async def sync_wearable_log(payload: SyncRequest) -> SyncSanitizedResponse:
    """Ingest local wearable log, compute rolling z-scores, run GRU inference, and return sanitized labels."""
    try:
        log_record = parser.parse_record(payload.log.model_dump())
        store.append_log(log_record)

        user_logs = store.get_user_logs(payload.user_id)
        
        # 1. Compute rolling z-scores
        z_dict = zscore.compute_infradian_zscores(payload.user_id, log_record, history_logs=user_logs)
        
        # 2. Infradian cycle phase
        cycle_annot = cycle.estimate_cycle_phase(log_record.date, user_logs)

        # 3. Construct 7-day sequence for GRU inference
        recent_7 = user_logs[-7:]
        seq_data = []
        for l in recent_7:
            lz = zscore.compute_infradian_zscores(payload.user_id, l, history_logs=user_logs)
            seq_data.append([
                lz.get("hrv_rmssd", {}).get("z_score") or 0.0,
                lz.get("sleep_hours", {}).get("z_score") or 0.0,
                lz.get("deep_sleep_pct", {}).get("z_score") or 0.0,
                lz.get("rem_sleep_pct", {}).get("z_score") or 0.0,
                lz.get("temp_trough_c", {}).get("z_score") or 0.0,
                lz.get("energy_level", {}).get("z_score") or 0.0,
                lz.get("symptom_severity", {}).get("z_score") or 0.0,
            ])

        # Pad to 7 days if fewer than 7 available
        while len(seq_data) < 7:
            seq_data.insert(0, [0.0] * 7)

        gru_model = get_gru_model()
        seq_tensor = np.array(seq_data, dtype=np.float32)
        pred_res = gru_model.predict_window(seq_tensor)

        cognitive_window = str(pred_res["window"])
        confidence = float(pred_res["confidence"])

        sanitized = (
            f"Bio-rhythmic sync complete. Current capacity: {cognitive_window} "
            f"({cycle_annot.phase.capitalize()} phase, Cycle Day {cycle_annot.cycle_day or 'N/A'})."
        )

        return SyncSanitizedResponse(
            user_id=payload.user_id,
            sync_date=log_record.date,
            cognitive_window=cognitive_window,
            cognitive_confidence=confidence,
            infradian_phase=cycle_annot.phase,
            infradian_cycle_day=cycle_annot.cycle_day,
            sanitized_status=sanitized,
        )
    except Exception as exc:
        logger.error("Error during sync for %s: %s", payload.user_id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Sync execution failed: {str(exc)}",
        ) from exc


@router.post(
    "/calendar-recommendation",
    response_model=CalendarRecommendationResponse,
    status_code=status.HTTP_200_OK,
    summary="Get calendar scheduling action labels",
)
async def get_calendar_recommendation(payload: CalendarRecommendationRequest) -> CalendarRecommendationResponse:
    """Return bio-rhythmic calendar scheduling recommendations."""
    user_logs = store.get_user_logs(payload.user_id)
    cycle_annot = cycle.estimate_cycle_phase(date.today(), user_logs) if user_logs else None

    event_type = payload.event_type.lower()

    if event_type in ("negotiation", "empathy"):
        action = f"Schedule {payload.event_title} during High-Empathy Phase"
        opt_phase = "follicular / ovulatory"
        match = "Empathy/Meetings Window"
        summary = "Estrogen elevation in late follicular phase enhances verbal fluency, empathy, and collaborative negotiation outcomes."
    elif event_type in ("strategy", "deep_work"):
        action = f"Schedule {payload.event_title} during Peak Energy Window"
        opt_phase = "late follicular"
        match = "Peak Energy & High Focus"
        summary = "Peak neuro-metabolic energy aligns with mid-cycle estrogen surge, optimal for high-stakes strategic decisions."
    elif event_type in ("collaboration", "team_sync"):
        action = f"Schedule {payload.event_title} during Mid-Cycle Active Phase"
        opt_phase = "follicular"
        match = "High Focus & Active Collaboration"
        summary = "Optimal energy and social responsiveness for team alignment."
    else:  # rest / light_tasks
        action = f"Schedule {payload.event_title} during Low-Load Recovery Window"
        opt_phase = "luteal / menstrual"
        match = "Full Rest & Recovery"
        summary = "Progesterone dominance requires reduced cognitive overload and protected focus time."

    return CalendarRecommendationResponse(
        user_id=payload.user_id,
        event_title=payload.event_title,
        event_action=action,
        optimal_phase=opt_phase,
        cognitive_capacity_match=match,
        recommendation_summary=summary,
    )


@router.get(
    "/perimenopause-score/{user_id}",
    response_model=PerimenopauseScoreResponse,
    status_code=status.HTTP_200_OK,
    summary="Get sanitized perimenopause transition risk score",
)
async def get_perimenopause_score(user_id: str) -> PerimenopauseScoreResponse:
    """Return sanitized early transition risk score percentage without raw biometric data exposure."""
    user_logs = store.get_user_logs(user_id)

    if not user_logs:
        # Fallback for demonstration / fresh users
        temp_std = 0.35
        hrv_drop = 15.0
        cycle_std = 2.5
        temp_mean = 36.50
        luteal_shift = 0.35
        hrv_mean = 55.0
        symptom_mean = 2.0
        age_proxy = 42.0
    else:
        temp_vals = [l.temp_trough_c for l in user_logs if l.temp_trough_c is not None]
        hrv_vals = [l.hrv_rmssd for l in user_logs if l.hrv_rmssd is not None]
        symptom_vals = [l.symptom_severity for l in user_logs if l.symptom_severity is not None]

        temp_std = float(np.std(temp_vals, ddof=1)) if len(temp_vals) >= 2 else 0.30
        temp_mean = float(np.mean(temp_vals)) if temp_vals else 36.50
        hrv_mean = float(np.mean(hrv_vals)) if hrv_vals else 50.0
        hrv_drop = 15.0
        cycle_std = 2.0
        luteal_shift = 0.35
        symptom_mean = float(np.mean(symptom_vals)) if symptom_vals else 2.0
        age_proxy = 42.0

    features = {
        "temp_trough_mean_6m": temp_mean,
        "temp_trough_std_6m": temp_std,
        "temp_luteal_shift_delta": luteal_shift,
        "hrv_rmssd_mean_6m": hrv_mean,
        "hrv_drop_pct": hrv_drop,
        "cycle_length_std_6m": cycle_std,
        "symptom_severity_mean_6m": symptom_mean,
        "age_proxy": age_proxy,
    }

    lgb_pred = get_lgb_predictor()
    pred_res = lgb_pred.predict_transition_risk(features)

    prob = float(pred_res["transition_probability"])
    risk_pct = round(prob * 100.0, 2)
    risk_cat = str(pred_res["risk_category"])

    guidance = (
        f"Infradian thermal stability score: {100.0 - risk_pct:.1f}%. "
        f"{risk_cat}. Proactive lifestyle optimization and baseline tracking recommended."
    )

    return PerimenopauseScoreResponse(
        user_id=user_id,
        transition_risk_percentage=risk_pct,
        risk_category=risk_cat,
        guidance_summary=guidance,
    )
