# Memory layer: stores and retrieves STM/LTM context with significance scoring.
import json
import re
from typing import Any

from app.core.config import get_settings
from app.core.time_utils import local_timestamp
from app.db.database import get_connection
from app.models.schemas import MemoryItem, MemoryOut


class MemoryManager:
    """Manages short-term and long-term memory for users."""

    def retrieve_context(self, user_id: str) -> list[str]:
        """Return combined LTM and recent STM content for prompt/context injection."""
        settings = get_settings()
        with get_connection() as conn:
            rows = conn.execute(
                '''
                SELECT content FROM memory
                WHERE user_id = ?
                ORDER BY
                    CASE memory_type WHEN 'LTM' THEN 0 ELSE 1 END,
                    created_at DESC
                LIMIT ?
                ''',
                (user_id, settings.stm_limit + 5),
            ).fetchall()
        return [row["content"] for row in rows]

    def store_interaction(self, user_id: str, message: str, response: str, intent: str) -> None:
        """Store request/response in STM or LTM based on significance score."""
        score = self.score_significance(message=message, response=response, intent=intent)
        memory_type = "LTM" if score >= get_settings().ltm_significance_threshold else "STM"
        content = f"User request: {message} | System response: {response}"
        metadata = {"intent": intent, "scoring_version": "v1"}

        with get_connection() as conn:
            conn.execute(
                '''
                INSERT INTO memory (user_id, memory_type, content, significance, metadata, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ''',
                (user_id, memory_type, content, score, json.dumps(metadata), local_timestamp()),
            )
            self._trim_stm(conn, user_id)

    def score_significance(self, message: str, response: str, intent: str) -> int:
        """Calculate an explainable significance score from 0 upward.

        Scoring logic:
        - HR domain intent gets base score.
        - Date/time mentions matter because they affect follow-up context.
        - Policy/approval/manager terms are significant.
        - Longer specific requests carry more future context.
        - Personal preferences are high-value LTM candidates.
        """
        text = f"{message} {response}".lower()
        score = 0

        if intent in {"leave", "scheduling", "compliance"}:
            score += 2

        if re.search(r"\b(today|tomorrow|next week|monday|tuesday|wednesday|thursday|friday|\d{4}-\d{2}-\d{2})\b", text):
            score += 2

        if any(term in text for term in ["approved", "manager", "policy", "compliance", "leave balance"]):
            score += 2

        if any(term in text for term in ["prefer", "always", "usually", "remote", "morning shift"]):
            score += 3

        if len(message.split()) >= 10:
            score += 1

        return score

    def get_user_memory(self, user_id: str) -> MemoryOut:
        """Return user memory grouped into STM and LTM."""
        with get_connection() as conn:
            rows = conn.execute(
                '''
                SELECT * FROM memory
                WHERE user_id = ?
                ORDER BY created_at DESC
                ''',
                (user_id,),
            ).fetchall()

        items = [self._row_to_memory_item(row) for row in rows]
        return MemoryOut(
            user_id=user_id,
            stm=[item for item in items if item.memory_type == "STM"],
            ltm=[item for item in items if item.memory_type == "LTM"],
        )

    def clear_user_memory(self, user_id: str) -> int:
        """Delete a user's memory records and return deleted count.

        This is allowed because only audit logs are append-only.
        """
        with get_connection() as conn:
            count = conn.execute("SELECT COUNT(*) AS total FROM memory WHERE user_id = ?", (user_id,)).fetchone()["total"]
            conn.execute("DELETE FROM memory WHERE user_id = ?", (user_id,))
        return int(count)

    @staticmethod
    def _trim_stm(conn: Any, user_id: str) -> None:
        """Keep only the newest configured number of STM records."""
        limit = get_settings().stm_limit
        conn.execute(
            '''
            DELETE FROM memory
            WHERE user_id = ?
              AND memory_type = 'STM'
              AND id NOT IN (
                  SELECT id FROM memory
                  WHERE user_id = ? AND memory_type = 'STM'
                  ORDER BY created_at DESC
                  LIMIT ?
              )
            ''',
            (user_id, user_id, limit),
        )

    @staticmethod
    def _row_to_memory_item(row: Any) -> MemoryItem:
        """Convert SQLite row into MemoryItem."""
        metadata = json.loads(row["metadata"]) if row["metadata"] else None
        return MemoryItem(
            id=row["id"],
            user_id=row["user_id"],
            memory_type=row["memory_type"],
            content=row["content"],
            significance=row["significance"],
            metadata=metadata,
            created_at=row["created_at"],
        )
