"""
Vitals logging.

- POST /api/vitals - Log new vitals for a patient
"""

from uuid import UUID

from fastapi import APIRouter, Depends
from supabase import Client

from app.database import get_supabase_dependency
from app.exceptions import bad_request
from app.schemas import VitalsCreate, VitalsResponse

router = APIRouter(prefix="/vitals", tags=["vitals"])


@router.post("", response_model=VitalsResponse)
def create_vitals(
    payload: VitalsCreate,
    db: Client = Depends(get_supabase_dependency),
) -> dict:
    """
    Log a new vital reading for a patient.

    At least one of systolic, diastolic, weight_kg, heart_rate should be set.
    **Used by:** Bubble "Submit Vitals" and Dify agents.
    """
    if not any(
        [
            payload.systolic is not None,
            payload.diastolic is not None,
            payload.weight_kg is not None,
            payload.heart_rate is not None,
        ]
    ):
        raise bad_request("At least one vital (systolic, diastolic, weight_kg, heart_rate) is required")
    row = {
        "patient_id": str(payload.patient_id),
        "systolic": payload.systolic,
        "diastolic": payload.diastolic,
        "weight_kg": payload.weight_kg,
        "heart_rate": payload.heart_rate,
    }
    r = db.table("vitals").insert(row).execute()
    if not r.data or len(r.data) == 0:
        raise bad_request("Insert failed")
    return r.data[0]
