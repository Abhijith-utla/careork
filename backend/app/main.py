"""
CareOrchestrator AI - FastAPI application entrypoint.

Run: uvicorn app.main:app --reload
API docs: http://localhost:8000/docs
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import __version__
from app.config import get_settings
from app.database import get_supabase
from app.routes import appointments, escalations, messages, patients, risk, trigger, vitals


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: validate DB connection. Shutdown: nothing to close."""
    settings = get_settings()
    try:
        get_supabase()
    except Exception as e:
        raise RuntimeError(f"Supabase config invalid: {e}") from e
    yield


app = FastAPI(
    title="CareOrchestrator AI API",
    description="Backend for multi-agent healthcare workflow automation. Used by Dify agents and Bubble.io dashboard.",
    version=__version__,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Return consistent JSON error for unhandled exceptions."""
    import traceback
    # Log the full error for debugging
    print(f"ERROR: {exc}")
    traceback.print_exc()
    return JSONResponse(
        status_code=500,
        content={
            "detail": str(exc),  # Show actual error message
            "error_code": "INTERNAL_ERROR",
            "error_type": type(exc).__name__,
        },
    )


# --- Mount routers under /api ---
api_prefix = settings.api_prefix.rstrip("/")
app.include_router(patients.router, prefix=api_prefix)
app.include_router(vitals.router, prefix=api_prefix)
app.include_router(risk.router, prefix=api_prefix)
app.include_router(appointments.router, prefix=api_prefix)
app.include_router(messages.router, prefix=api_prefix)
app.include_router(escalations.router, prefix=api_prefix)
app.include_router(trigger.router, prefix=api_prefix)


@app.get("/health", tags=["health"])
def health():
    """
    Health check for deployment and load balancers.
    Verifies Supabase connection at startup; this endpoint is cheap.
    """
    return {
        "status": "ok",
        "version": __version__,
        "database": "connected",
    }


@app.get("/", tags=["health"])
def root():
    """Redirect to API docs."""
    return {"message": "CareOrchestrator AI API", "docs": "/docs", "health": "/health"}
