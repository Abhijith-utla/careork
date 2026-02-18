"""
Appointment scheduling.

- POST /api/appointments - Schedule an appointment
"""

from fastapi import APIRouter, Depends
from supabase import Client

from app.database import get_supabase_dependency
from app.exceptions import bad_request
from app.schemas import AppointmentCreate, AppointmentResponse

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.post("", response_model=AppointmentResponse)
def create_appointment(
    payload: AppointmentCreate,
    db: Client = Depends(get_supabase_dependency),
) -> dict:
    """
    Schedule an appointment for a patient.

    **Used by:** Scheduling Agent (Dify) via book_appointment(...).
    """
    row = {
        "patient_id": str(payload.patient_id),
        "provider_id": payload.provider_id,
        "scheduled_for": payload.scheduled_for.isoformat(),
        "status": "scheduled",
        "appointment_type": payload.appointment_type,
    }
    r = db.table("appointments").insert(row).execute()
    if not r.data or len(r.data) == 0:
        raise bad_request("Insert failed")
    return r.data[0]
