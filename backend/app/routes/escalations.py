"""
Escalations (alerts for human review).

- GET /api/escalations - List escalations, optionally filtered by status
"""

from fastapi import APIRouter, Depends, Query
from supabase import Client

from app.database import get_supabase_dependency
from app.schemas import EscalationResponse

router = APIRouter(prefix="/escalations", tags=["escalations"])


@router.get("", response_model=list[EscalationResponse])
def get_escalations(
    status: str | None = Query(None, description="Filter by status: open, approved, overridden, dismissed"),
    limit: int = Query(100, ge=1, le=500),
    db: Client = Depends(get_supabase_dependency),
) -> list:
    """
    Get escalation alerts, most recent first.

    **Used by:** Provider dashboard (Bubble) and Dify for human-in-loop.
    """
    q = db.table("escalations").select("*").order("created_at", desc=True).limit(limit)
    if status:
        q = q.eq("status", status)
    r = q.execute()
    return r.data or []
