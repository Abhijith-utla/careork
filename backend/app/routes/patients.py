"""
Patient CRUD and vitals listing.

- POST /api/patients - Create patient
- GET  /api/patients/{id}/vitals - Get vitals for a patient
"""

from uuid import UUID

from fastapi import APIRouter, Depends
from supabase import Client

from app.database import get_supabase_dependency
from app.exceptions import bad_request, not_found
from app.schemas import PatientCreate, PatientResponse, VitalsResponse

router = APIRouter(prefix="/patients", tags=["patients"])


@router.get("/{patient_id}", response_model=PatientResponse)
def get_patient(
    patient_id: UUID,
    db: Client = Depends(get_supabase_dependency),
) -> dict:
    """Get a single patient by id. Used by dashboard and Dify agents."""
    r = db.table("patients").select("*").eq("id", str(patient_id)).execute()
    if not r.data or len(r.data) == 0:
        raise not_found("Patient", patient_id)
    return r.data[0]


@router.post("", response_model=PatientResponse)
def create_patient(
    payload: PatientCreate,
    db: Client = Depends(get_supabase_dependency),
) -> dict:
    """
    Create a new patient.

    Returns the created patient with id, created_at, updated_at.
    """
    row = {
        "name": payload.name,
        "age": payload.age,
        "conditions": payload.conditions,
        "phone": payload.phone,
        "email": payload.email,
        "provider_id": payload.provider_id,
    }
    try:
        r = db.table("patients").insert(row).execute()
        if not r.data or len(r.data) == 0:
            raise bad_request("Insert failed - no data returned")
        return r.data[0]
    except Exception as e:
        # Log the actual Supabase error
        print(f"Supabase insert error: {e}")
        print(f"Row data: {row}")
        raise bad_request(f"Database error: {str(e)}")


@router.get("/{patient_id}/vitals", response_model=list[VitalsResponse])
def get_patient_vitals(
    patient_id: UUID,
    limit: int = 100,
    db: Client = Depends(get_supabase_dependency),
) -> list:
    """
    Get vitals for a patient, most recent first.

    **Used by:** Clinical Agent (Dify) via get_patient_vitals(patient_id).
    """
    r = (
        db.table("vitals")
        .select("*")
        .eq("patient_id", str(patient_id))
        .order("recorded_at", desc=True)
        .limit(limit)
        .execute()
    )
    return r.data or []
