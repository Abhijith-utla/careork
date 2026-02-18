"""
Clinical risk scoring for home healthcare (CHF-focused).

Used by GET /api/risk-score/{patient_id} and by trigger-agents flow.
Scores 0-100 with level and reasons; aligns with build plan rules.
"""

from datetime import datetime, timedelta
from uuid import UUID
from typing import Any

# Rule-based scoring (build plan):
# - Systolic > 160: +25
# - Weight gain > 3 lbs in 48h: +30
# - Abnormal HR: +20
# Risk > 60 → recommend notify provider

# We work in kg; 3 lbs ≈ 1.36 kg
WEIGHT_GAIN_THRESHOLD_KG = 1.36
WEIGHT_LOOKBACK_HOURS = 48
SYSTOLIC_HIGH = 160
DIASTOLIC_HIGH = 95
HR_LOW = 50
HR_HIGH = 120


def _parse_vital(value: Any) -> float | int | None:
    if value is None:
        return None
    try:
        if isinstance(value, (int, float)):
            return value
        return float(value)
    except (TypeError, ValueError):
        return None


def compute_risk_from_vitals(
    current: dict[str, Any],
    previous_vitals: list[dict[str, Any]] | None = None,
) -> tuple[float, list[str], str | None]:
    """
    Compute 0-100 risk score from current vitals and optional recent history.

    Returns:
        (risk_score, reasons, recommendation)
    """
    reasons: list[str] = []
    score = 0.0

    systolic = _parse_vital(current.get("systolic"))
    diastolic = _parse_vital(current.get("diastolic"))
    weight_kg = _parse_vital(current.get("weight_kg"))
    heart_rate = _parse_vital(current.get("heart_rate"))

    if systolic is not None and systolic > SYSTOLIC_HIGH:
        score += 25
        reasons.append(f"Systolic BP elevated ({systolic} mmHg > {SYSTOLIC_HIGH})")

    if diastolic is not None and diastolic > DIASTOLIC_HIGH:
        score += 15
        reasons.append(f"Diastolic BP elevated ({diastolic} mmHg > {DIASTOLIC_HIGH})")

    if heart_rate is not None and (heart_rate < HR_LOW or heart_rate > HR_HIGH):
        score += 20
        reasons.append(f"Abnormal heart rate ({heart_rate} bpm)")

    # Weight gain in last 48h
    if weight_kg is not None and previous_vitals:
        # Sort by recorded_at desc and take recent
        sorted_prev = sorted(
            (v for v in previous_vitals if _parse_vital(v.get("weight_kg")) is not None),
            key=lambda x: x.get("recorded_at") or x.get("created_at") or "",
            reverse=True,
        )
        for p in sorted_prev[:10]:
            pw = _parse_vital(p.get("weight_kg"))
            if pw is not None and (weight_kg - pw) >= WEIGHT_GAIN_THRESHOLD_KG:
                score += 30
                reasons.append(
                    f"Weight gain ≥{WEIGHT_GAIN_THRESHOLD_KG:.1f} kg in recent readings (current {weight_kg} kg)"
                )
                break

    risk_score = min(100.0, max(0.0, score))
    if risk_score >= 70:
        level = "critical"
        recommendation = "Urgent: notify provider and consider escalation."
    elif risk_score >= 60:
        level = "high"
        recommendation = "Notify provider and schedule follow-up (e.g. telehealth)."
    elif risk_score >= 40:
        level = "medium"
        recommendation = "Increase monitoring; consider follow-up if trend continues."
    else:
        level = "low"
        recommendation = "Continue routine monitoring."

    return risk_score, reasons, recommendation


def get_risk_level(risk_score: float) -> str:
    """Map numeric score to level string."""
    if risk_score >= 70:
        return "critical"
    if risk_score >= 60:
        return "high"
    if risk_score >= 40:
        return "medium"
    return "low"
