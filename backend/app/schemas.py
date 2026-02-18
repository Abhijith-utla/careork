"""
Pydantic request/response models for API validation and serialization.

All API inputs and outputs use these schemas for consistency and OpenAPI docs.
"""

from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


# --- Patients ---


class PatientCreate(BaseModel):
    """Payload for POST /api/patients."""

    name: str = Field(..., min_length=1, max_length=255, description="Full name")
    age: int = Field(..., ge=1, le=150, description="Age in years")
    conditions: list[str] = Field(default_factory=list, description="e.g. ['CHF', 'diabetes']")
    phone: str | None = Field(None, max_length=50)
    email: str | None = Field(None, max_length=255)
    provider_id: str | None = Field(None, max_length=100)


class PatientResponse(BaseModel):
    """Response for patient resource."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    age: int
    conditions: list[str]
    phone: str | None
    email: str | None
    provider_id: str | None
    created_at: datetime
    updated_at: datetime


# --- Vitals ---


class VitalsCreate(BaseModel):
    """Payload for POST /api/vitals."""

    patient_id: UUID
    systolic: int | None = Field(None, ge=0, le=300)
    diastolic: int | None = Field(None, ge=0, le=200)
    weight_kg: float | None = Field(None, gt=0, lt=500)
    heart_rate: int | None = Field(None, ge=0, le=250)


class VitalsResponse(BaseModel):
    """Single vital reading."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    patient_id: UUID
    systolic: int | None
    diastolic: int | None
    weight_kg: float | None
    heart_rate: int | None
    recorded_at: datetime
    created_at: datetime


# --- Risk score ---


class RiskScoreResponse(BaseModel):
    """Response for GET /api/risk-score/{patient_id}."""

    patient_id: UUID
    risk_score: float = Field(..., ge=0, le=100, description="0-100 risk score")
    level: str = Field(..., description="low | medium | high | critical")
    reasons: list[str] = Field(default_factory=list)
    recommendation: str | None = None
    computed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# --- Appointments ---


class AppointmentCreate(BaseModel):
    """Payload for POST /api/appointments."""

    patient_id: UUID
    provider_id: str = Field(..., min_length=1, max_length=100)
    scheduled_for: datetime
    appointment_type: str = Field(default="telehealth", max_length=50)


class AppointmentResponse(BaseModel):
    """Response for appointment resource."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    patient_id: UUID
    provider_id: str
    scheduled_for: datetime
    status: str
    appointment_type: str
    created_at: datetime
    updated_at: datetime


# --- Messages (engagement) ---


class MessageCreate(BaseModel):
    """Payload for POST /api/messages."""

    patient_id: UUID
    message: str = Field(..., min_length=1, max_length=2000)
    channel: str = Field(default="sms", pattern="^(sms|email|app)$")


class MessageResponse(BaseModel):
    """Response after sending a message (logged to engagement_logs)."""

    id: UUID
    patient_id: UUID
    channel: str
    message_sent: str
    created_at: datetime


# --- Escalations ---


class EscalationResponse(BaseModel):
    """Single escalation record for GET /api/escalations."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    patient_id: UUID
    risk_score: float
    agent_recommendation: str | None
    reason: str | None
    status: str
    created_at: datetime
    updated_at: datetime


# --- Trigger agents (Bubble / Dify integration) ---


class TriggerVitalsPayload(BaseModel):
    """Payload for POST /api/trigger-agents (same shape as vitals for convenience)."""

    patient_id: UUID
    systolic: int | None = Field(None, ge=0, le=300)
    diastolic: int | None = Field(None, ge=0, le=200)
    weight_kg: float | None = Field(None, gt=0, lt=500)
    heart_rate: int | None = Field(None, ge=0, le=250)


class TriggerAgentsResponse(BaseModel):
    """Response for POST /api/trigger-agents."""

    success: bool
    vitals_id: UUID | None = None
    risk_score: float | None = None
    message: str
    webhook_triggered: bool = False


# --- Generic error / health ---


class HealthResponse(BaseModel):
    """GET /health."""

    status: str = "ok"
    version: str
    database: str = "connected"
