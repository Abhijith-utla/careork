# CareOrchestrator AI - API Endpoints

Base URL: `http://localhost:8000` (or your deployment URL).  
All API routes are under `/api` unless noted.

---

## Health

| Method | Path     | Description        |
|--------|----------|--------------------|
| GET    | /health  | Health check       |
| GET    | /        | API info + link to docs |

---

## Patients

| Method | Path                    | Description              |
|--------|-------------------------|--------------------------|
| POST   | /api/patients           | Create patient           |
| GET    | /api/patients/{id}      | Get patient by id        |
| GET    | /api/patients/{id}/vitals | Get vitals for patient |

**POST /api/patients** body:
```json
{
  "name": "Jane Doe",
  "age": 68,
  "conditions": ["CHF", "hypertension"],
  "phone": "+15551234567",
  "email": null,
  "provider_id": "provider-1"
}
```

---

## Vitals

| Method | Path           | Description        |
|--------|----------------|--------------------|
| POST   | /api/vitals    | Log new vitals     |

**POST /api/vitals** body:
```json
{
  "patient_id": "uuid",
  "systolic": 155,
  "diastolic": 92,
  "weight_kg": 72.5,
  "heart_rate": 88
}
```
At least one of `systolic`, `diastolic`, `weight_kg`, `heart_rate` is required.

---

## Risk Score

| Method | Path                         | Description                    |
|--------|------------------------------|--------------------------------|
| GET    | /api/risk-score/{patient_id} | Compute risk from latest vitals |

Response: `risk_score` (0–100), `level`, `reasons`, `recommendation`, `computed_at`.

---

## Appointments

| Method | Path                | Description          |
|--------|---------------------|----------------------|
| POST   | /api/appointments    | Schedule appointment |

**POST /api/appointments** body:
```json
{
  "patient_id": "uuid",
  "provider_id": "provider-1",
  "scheduled_for": "2026-02-20T14:00:00Z",
  "appointment_type": "telehealth"
}
```

---

## Messages (Engagement)

| Method | Path            | Description              |
|--------|-----------------|--------------------------|
| POST   | /api/messages   | Send message (logs only) |

**POST /api/messages** body:
```json
{
  "patient_id": "uuid",
  "message": "Your weight increased. Telehealth scheduled tomorrow 2pm.",
  "channel": "sms"
}
```
`channel`: `sms` | `email` | `app`.

---

## Escalations

| Method | Path              | Description                    |
|--------|-------------------|--------------------------------|
| GET    | /api/escalations  | List escalations (optional ?status=open) |

---

## Trigger Agents (Bubble / Dify)

| Method | Path                 | Description                                      |
|--------|----------------------|--------------------------------------------------|
| POST   | /api/trigger-agents  | Submit vitals, compute risk, create escalation, call webhook |

**POST /api/trigger-agents** body (same shape as vitals):
```json
{
  "patient_id": "uuid",
  "systolic": 165,
  "diastolic": 95,
  "weight_kg": 76.2,
  "heart_rate": 92
}
```

Behavior:
1. Inserts vitals into DB.
2. Computes risk from current + recent vitals.
3. If risk ≥ 60, creates an open escalation.
4. If `TRIGGER_AGENTS_WEBHOOK_URL` is set, POSTs payload to that URL (e.g. Dify).

---

## OpenAPI

- Swagger UI: `/docs`
- ReDoc: `/redoc`
