"""Unit & Integration Tests for Layer 2 — Local AI Baseline & Infradian Cycle."""

from datetime import date, timedelta
import pytest
from app.ingestion.schemas import DailyLog
from app.ingestion import store
from app.baseline.zscore import RollingZScoreEngine, _compute_metric_baseline
from app.baseline.cycle import estimate_cycle_phase, _day_to_phase
from app.baseline import baseline_service


@pytest.fixture(autouse=True)
def reset_store():
    store.clear_all()
    yield
    store.clear_all()


def test_single_point_z_score_returns_none():
    """Verify n < 2 observations return z_score = None (insufficient data)."""
    dates = [date(2024, 3, 1)]
    values = [7.5]
    baseline = _compute_metric_baseline(dates, values, "energy_level")
    assert len(baseline.points) == 1
    assert baseline.points[0].z_score is None
    assert baseline.points[0].window_std is None


def test_z_score_exact_mathematical_calculation():
    """Verify z = (x - mu) / sigma against hand-calculated values.

    For values [10.0, 20.0]:
      mu = 15.0
      sigma (ddof=1) = sqrt(((10-15)^2 + (20-15)^2)/1) = sqrt(50) = 7.0710678...
      z2 = (20 - 15) / 7.0710678 = 5 / 7.0710678 = 0.70710678...
    """
    dates = [date(2024, 3, 1), date(2024, 3, 2)]
    values = [10.0, 20.0]
    baseline = _compute_metric_baseline(dates, values, "test_metric")

    p1 = baseline.points[0]
    p2 = baseline.points[1]

    assert p1.z_score is None  # n=1
    assert p2.window_mean == 15.0
    assert pytest.approx(p2.window_std, 0.001) == 7.0711
    assert pytest.approx(p2.z_score, 0.001) == 0.7071


def test_constant_signal_zero_variance_returns_none():
    """Verify constant values (sigma = 0) return z_score = None rather than division by zero error."""
    dates = [date(2024, 3, i) for i in range(1, 6)]
    values = [5.0, 5.0, 5.0, 5.0, 5.0]
    baseline = _compute_metric_baseline(dates, values, "constant_metric")

    for p in baseline.points[1:]:
        assert p.window_std == 0.0
        assert p.z_score is None  # standard deviation = 0 -> null z-score


def test_infradian_cycle_phase_mapping():
    """Verify day to cycle phase mapping logic."""
    assert _day_to_phase(1) == "menstrual"
    assert _day_to_phase(5) == "menstrual"
    assert _day_to_phase(6) == "follicular"
    assert _day_to_phase(13) == "follicular"
    assert _day_to_phase(14) == "ovulatory"
    assert _day_to_phase(16) == "ovulatory"
    assert _day_to_phase(17) == "luteal"
    assert _day_to_phase(28) == "luteal"
    assert _day_to_phase(32) == "luteal"  # Extended cycle defaults to luteal


def test_full_30_day_baseline_simulation():
    """Integration test: Simulate 30 days of daily biometric logs across an infradian cycle."""
    user_id = "sim_user_01"
    start_date = date(2024, 1, 1)

    # Synthetic 30-day simulation of infradian cycle fluctuations
    for i in range(30):
        current_date = start_date + timedelta(days=i)
        is_period = (i == 0)  # Day 1 is period start

        # Energy fluctuates across phases: lower in menstrual, peak in follicular/ovulatory, mild drop in luteal
        energy = 5.0 + 2.0 * ((i % 28) / 28.0)

        log = DailyLog(
            user_id=user_id,
            date=current_date,
            energy_level=round(energy, 2),
            mood_score=6.5,
            sleep_hours=7.5,
            symptom_severity=2.0,
            flow_intensity=3 if i < 4 else None,
            is_period_start=is_period,
        )
        store.append_log(log)

    # Compute baseline as of Day 30
    res = baseline_service.compute_baseline(user_id=user_id, as_of=start_date + timedelta(days=29))

    assert res.user_id == user_id
    assert res.baseline.total_logs_used == 30

    energy_baseline = res.baseline.metrics["energy_level"]
    assert len(energy_baseline.points) == 30
    assert energy_baseline.latest_z is not None

    # Verify cycle estimation at Day 30 (29 days after period start = Cycle Day 30)
    assert res.current_cycle.cycle_day == 30
    assert res.current_cycle.phase == "luteal"
