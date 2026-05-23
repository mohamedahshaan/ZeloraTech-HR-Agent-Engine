# API route layer: exposes health, request, audit, and memory endpoints.
from fastapi import APIRouter, Query

from app.core.config import get_settings
from app.db.database import get_connection
from app.memory.manager import MemoryManager
from app.models.schemas import AuditItem, HealthOut, MemoryOut, RequestIn, RequestOut
from app.services.audit import AuditLogger
from app.services.orchestrator import Orchestrator

router = APIRouter()
orchestrator = Orchestrator()
memory_manager = MemoryManager()
audit_logger = AuditLogger()


@router.get("/health", response_model=HealthOut)
def health() -> HealthOut:
    """Health check endpoint for app and database."""
    database_status = "ok"
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1").fetchone()
    except Exception:
        database_status = "error"

    return HealthOut(status="ok", app=get_settings().app_name, database=database_status)


@router.post("/request", response_model=RequestOut)
async def handle_request(payload: RequestIn) -> RequestOut:
    """Handle a natural-language HR automation request."""
    return await orchestrator.handle(payload)


@router.get("/audit", response_model=list[AuditItem])
def get_audit_logs(limit: int = Query(100, ge=1, le=500)) -> list[AuditItem]:
    """Retrieve newest audit logs."""
    return audit_logger.list_logs(limit=limit)


@router.get("/memory/{user_id}", response_model=MemoryOut)
def get_memory(user_id: str) -> MemoryOut:
    """Retrieve STM and LTM memory for a user."""
    return memory_manager.get_user_memory(user_id)


@router.delete("/memory/{user_id}")
def clear_memory(user_id: str) -> dict[str, int | str]:
    """Clear user memory records. Audit logs remain immutable."""
    deleted = memory_manager.clear_user_memory(user_id)
    return {"user_id": user_id, "deleted": deleted}
