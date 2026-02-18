"""
Trigger agents when new vitals are submitted (Bubble / Dify integration).

- POST /api/trigger-agents - Insert vitals, compute risk, optionally create escalation, call webhook
"""

from datetime import datetime, timezone
from uuid import UUID

import httpx
from fastapi import APIRouter, Depends
from supabase import Client

from app.config import get_settings
from app.database import get_supabase_dependency
from app.exceptions import bad_request
from app.schemas import TriggerAgentsResponse, TriggerVitalsPayload
from app.services.risk import compute_risk_from_vitals, get_risk_level

router = APIRouter(prefix="/trigger-agents", tags=["trigger"])


@router.post("", response_model=TriggerAgentsResponse)
def trigger_agents(
    payload: TriggerVitalsPayload,
    db: Client = Depends(get_supabase_dependency),
) -> TriggerAgentsResponse:
    """
    Submit vitals and trigger the agent pipeline.

    1. Insert vitals into DB
    2. Compute risk score from current + recent vitals
    3. If risk >= 60, create an escalation for human review
    4. If TRIGGER_AGENTS_WEBHOOK_URL is set, POST to it (e.g. Dify webhook)

    **Called by:** Bubble "Submit Vitals" button so agents respond automatically.
    """
    if not any(
        [
            payload.systolic is not None,
            payload.diastolic is not None,
            payload.weight_kg is not None,
            payload.heart_rate is not None,
        ]
    ):
        raise bad_request("At least one vital is required")

    # 1. Insert vitals
    row = {
        "patient_id": str(payload.patient_id),
        "systolic": payload.systolic,
        "diastolic": payload.diastolic,
        "weight_kg": payload.weight_kg,
        "heart_rate": payload.heart_rate,
    }
    r = db.table("vitals").insert(row).execute()
    if not r.data or len(r.data) == 0:
        raise bad_request("Failed to save vitals")
    raw_id = r.data[0].get("id")
    vitals_id = str(raw_id) if raw_id else None

    # 2. Get recent vitals for risk calculation
    prev_r = (
        db.table("vitals")
        .select("*")
        .eq("patient_id", str(payload.patient_id))
        .order("recorded_at", desc=True)
        .limit(21)
        .execute()
    )
    all_vitals = list(prev_r.data or [])
    current = all_vitals[0] if all_vitals else {}
    previous = all_vitals[1:]

    score, reasons, recommendation = compute_risk_from_vitals(current, previous)
    risk_score = round(score, 1)
    level = get_risk_level(score)

    # 3. Create escalation if high risk
    if risk_score >= 60:
        db.table("escalations").insert(
            {
                "patient_id": str(payload.patient_id),
                "risk_score": risk_score,
                "agent_recommendation": recommendation,
                "reason": "; ".join(reasons) if reasons else None,
                "status": "open",
            }
        ).execute()

    # 4. Optional webhook (Dify)
    webhook_triggered = False
    settings = get_settings()
    if settings.trigger_agents_webhook_url and settings.trigger_agents_webhook_url.strip():
        try:
            with httpx.Client(timeout=10.0) as client:
                client.post(
                    settings.trigger_agents_webhook_url.strip(),
                    json={
                        "patient_id": str(payload.patient_id),
                        "vitals_id": vitals_id,
                        "risk_score": risk_score,
                        "level": level,
                        "reasons": reasons,
                        "recommendation": recommendation,
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                    },
                )
            webhook_triggered = True
        except Exception:
            pass  # Don't fail the request if webhook fails

    return TriggerAgentsResponse(
        success=True,
        vitals_id=UUID(vitals_id) if vitals_id else None,
        risk_score=risk_score,
        message="Vitals saved; agents triggered." + (" Webhook called." if webhook_triggered else ""),
        webhook_triggered=webhook_triggered,
    )
