"""
Supabase client singleton and dependency.

Use get_supabase() in route handlers. Initialization happens once;
missing env vars raise at startup for fast failure.
"""

from functools import lru_cache
from supabase import create_client, Client

from app.config import get_settings


@lru_cache(maxsize=1)
def get_supabase() -> Client:
    """
    Cached Supabase client using service role key (full access).
    Requires SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in environment.
    """
    settings = get_settings()
    return create_client(
        settings.supabase_url,
        settings.supabase_service_role_key,
    )


def get_supabase_dependency() -> Client:
    """FastAPI dependency that returns the same Supabase client."""
    return get_supabase()
