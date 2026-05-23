# Audit service: writes append-only request logs and retrieves history.
from typing import Any
from app.core.time_utils import local_timestamp
from app.db.database import get_connection
from app.models.schemas import AuditItem


class AuditLogger:
    """Append-only audit logger for every orchestration request."""

    def log(
        self,
        request_id: str,
        user_id: str,
        request: str,
        intent: str,
        confidence: float,
        agent: str,
        response: str,
        status: str,
        error: str | None = None,
    ) -> None:
        """Insert one immutable audit row. No update/delete methods are exposed."""
        with get_connection() as conn:
            conn.execute(
                '''
                INSERT INTO audit_logs
                (request_id, user_id, request, intent, confidence, agent, response, status, error, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''',
                (request_id, user_id, request, intent, confidence, agent, response, status, error, local_timestamp()),
            )

    def list_logs(self, limit: int = 100) -> list[AuditItem]:
        """Return newest audit logs."""
        with get_connection() as conn:
            rows = conn.execute(
                '''
                SELECT * FROM audit_logs
                ORDER BY created_at DESC
                LIMIT ?
                ''',
                (limit,),
            ).fetchall()
        return [self._row_to_audit_item(row) for row in rows]

    @staticmethod
    def _row_to_audit_item(row: Any) -> AuditItem:
        """Convert SQLite row to audit schema."""
        return AuditItem(
            id=row["id"],
            request_id=row["request_id"],
            user_id=row["user_id"],
            request=row["request"],
            intent=row["intent"],
            confidence=row["confidence"],
            agent=row["agent"],
            response=row["response"],
            status=row["status"],
            error=row["error"],
            created_at=row["created_at"],
        )
