"""
Patient messaging (engagement log).

- POST /api/messages - Send a message to a patient (logs to engagement_logs)
"""

from fastapi import APIRouter, Depends
from supabase import Client

from app.database import get_supabase_dependency
from app.exceptions import bad_request
from app.schemas import MessageCreate, MessageResponse

router = APIRouter(prefix="/messages", tags=["messages"])


@router.post("", response_model=MessageResponse)
def send_message(
    payload: MessageCreate,
    db: Client = Depends(get_supabase_dependency),
) -> dict:
    """
    Log a message sent to a patient (SMS, email, or app).

    **Used by:** Patient Engagement Agent (Dify) via send_message(...).
    """
    row = {
        "patient_id": str(payload.patient_id),
        "channel": payload.channel,
        "message_sent": payload.message,
    }
    r = db.table("engagement_logs").insert(row).execute()
    if not r.data or len(r.data) == 0:
        raise bad_request("Insert failed")
    return r.data[0]
