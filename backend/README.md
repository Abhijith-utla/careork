# CareOrchestrator AI - Backend

FastAPI backend for the CareOrchestrator multi-agent healthcare workflow. Provides REST APIs for patients, vitals, risk scoring, appointments, messages, escalations, and agent triggering.

## Requirements

- Python 3.10+
- Supabase project (free tier)

## Quick start

1. **Clone / enter backend**
   ```bash
   cd backend
   ```

2. **Create virtualenv and install**
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and set:
   - `SUPABASE_URL` – from Supabase project settings → API
   - `SUPABASE_SERVICE_ROLE_KEY` – same page (service_role, not anon)

4. **Create database tables**
   - Open [Supabase SQL Editor](https://supabase.com/dashboard/project/_/sql)
   - Paste and run contents of `docs/SUPABASE_SCHEMA.sql`

5. **Run the API**
   ```bash
   uvicorn app.main:app --reload
   ```
   - API: http://localhost:8000  
   - Docs: http://localhost:8000/docs  

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `SUPABASE_URL` | Yes | Supabase project URL |
| `SUPABASE_SERVICE_ROLE_KEY` | Yes | Service role key (full access) |
| `API_HOST` | No | Default `0.0.0.0` |
| `API_PORT` | No | Default `8000` |
| `API_PREFIX` | No | Default `/api` |
| `TRIGGER_AGENTS_WEBHOOK_URL` | No | Dify webhook URL when vitals are submitted |
| `CORS_ORIGINS` | No | Comma-separated origins for CORS |

## API overview

- **POST /api/patients** – Create patient  
- **GET /api/patients/{id}** – Get patient  
- **GET /api/patients/{id}/vitals** – Get vitals  
- **POST /api/vitals** – Log vitals  
- **GET /api/risk-score/{patient_id}** – Compute risk (0–100)  
- **POST /api/appointments** – Schedule appointment  
- **POST /api/messages** – Log engagement message  
- **GET /api/escalations** – List escalations (?status=open)  
- **POST /api/trigger-agents** – Submit vitals + trigger pipeline (Bubble/Dify)  

See `docs/API_ENDPOINTS.md` for request/response shapes and `docs/SUPABASE_SCHEMA.sql` for the database schema.

## Integration

- **Bubble.io**: Call `POST /api/trigger-agents` when user submits vitals; bind tables to Supabase (same DB).
- **Dify**: Use these endpoints as Tools (get_patient_vitals, calculate_risk, notify_provider, book_appointment, send_message, create_escalation). Optionally set `TRIGGER_AGENTS_WEBHOOK_URL` so the backend calls your Dify webhook when vitals are posted.

## Deployment (Vercel)

1. Push backend to GitHub (or use Vercel CLI from `backend/`).
2. In Vercel: Import project, set root directory to `backend`, framework preset to Python.
3. Add env vars: `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY` (and optionally `TRIGGER_AGENTS_WEBHOOK_URL`, `CORS_ORIGINS`).
4. Deploy. API will be at `https://your-project.vercel.app`. Use `/docs` for Swagger.

For Railway/Heroku: run `uvicorn app.main:app --host 0.0.0.0 --port $PORT` as the web process.

## Project layout

```
backend/
├── app/
│   ├── main.py          # FastAPI app, CORS, routers
│   ├── config.py        # Settings from env
│   ├── database.py      # Supabase client
│   ├── schemas.py       # Pydantic request/response models
│   ├── exceptions.py    # HTTP exception helpers
│   ├── routes/          # Route modules
│   └── services/
│       └── risk.py      # Clinical risk scoring
├── docs/
│   ├── API_ENDPOINTS.md
│   └── SUPABASE_SCHEMA.sql
├── .env.example
├── requirements.txt
└── README.md
```
