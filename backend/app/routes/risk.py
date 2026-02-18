"""
Clinical risk scoring.

- GET /api/risk-score/{patient_id} - Calculate risk from latest vitals
"""

from uuid import UUID

from fastapi import APIRouter, Depends
from supabase import Client

from app.database import get_supabase_dependency
from app.exceptions import not_found
from app.schemas import RiskScoreResponse
from app.services.risk import (
    compute_risk_from_vitals,
    get_risk_level,
)

router = APIRouter(prefix="/risk-score", tags=["risk"])


@router.get("/{patient_id}", response_model=RiskScoreResponse)
def get_risk_score(
    patient_id: UUID,
    db: Client = Depends(get_supabase_dependency),
) -> RiskScoreResponse:
    """
    Compute 0-100 risk score from patient's latest vitals.

    Uses clinical rules: elevated BP, weight gain in 48h, abnormal HR.
    **Used by:** Clinical Decision Agent (Dify) via calculate_risk(vitals).
    """
    # Latest vitals
    r = (
        db.table("vitals")
        .select("*")
        .eq("patient_id", str(patient_id))
        .order("recorded_at", desc=True)
        .limit(1)
        .execute()
    )
    if not r.data or len(r.data) == 0:
        raise not_found("Patient or vitals", patient_id)

    current = r.data[0]

    # Previous vitals for weight trend (48h window)
    prev_r = (
        db.table("vitals")
        .select("*")
        .eq("patient_id", str(patient_id))
        .order("recorded_at", desc=True)
        .limit(20)
        .execute()
    )
    previous = list(prev_r.data or [])[1:]  # exclude current

    score, reasons, recommendation = compute_risk_from_vitals(current, previous)
    level = get_risk_level(score)

    from datetime import datetime, timezone

    return RiskScoreResponse(
        patient_id=patient_id,
        risk_score=round(score, 1),
        level=level,
        reasons=reasons,
        recommendation=recommendation,
        computed_at=datetime.now(timezone.utc),
    )
