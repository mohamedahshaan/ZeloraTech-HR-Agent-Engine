# Database layer: manages SQLite connection, tables, mock data, and audit immutability.
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.core.config import get_settings


def _sqlite_path_from_url(database_url: str) -> str:
    """Extract a filesystem path from a sqlite:/// URL."""
    prefix = "sqlite:///"
    if not database_url.startswith(prefix):
        raise ValueError("Only SQLite database URLs are supported in this assessment project.")
    return database_url.removeprefix(prefix)


def get_database_path() -> str:
    """Return SQLite database path from settings."""
    db_path = _sqlite_path_from_url(get_settings().database_url)
    if db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    return db_path


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Open a SQLite connection with row dictionaries enabled."""
    conn = sqlite3.connect(get_database_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Create database tables and seed mock users."""
    with get_connection() as conn:
        conn.executescript(
            '''
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                department TEXT NOT NULL,
                leave_balance INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                memory_type TEXT NOT NULL CHECK(memory_type IN ('STM', 'LTM')),
                content TEXT NOT NULL,
                significance INTEGER NOT NULL,
                metadata TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                request TEXT NOT NULL,
                intent TEXT NOT NULL,
                confidence REAL NOT NULL,
                agent TEXT NOT NULL,
                response TEXT NOT NULL,
                status TEXT NOT NULL,
                error TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TRIGGER IF NOT EXISTS prevent_audit_update
            BEFORE UPDATE ON audit_logs
            BEGIN
                SELECT RAISE(ABORT, 'audit_logs is append-only; UPDATE is not allowed');
            END;

            CREATE TRIGGER IF NOT EXISTS prevent_audit_delete
            BEFORE DELETE ON audit_logs
            BEGIN
                SELECT RAISE(ABORT, 'audit_logs is append-only; DELETE is not allowed');
            END;
            '''
        )
        conn.executemany(
            '''
            INSERT OR IGNORE INTO users (id, name, role, department, leave_balance)
            VALUES (?, ?, ?, ?, ?)
            ''',
            [
                ("u001", "Amina Perera", "Software Engineer", "Engineering", 12),
                ("u002", "Ravi Kumar", "HR Associate", "Human Resources", 8),
                ("u003", "Nimal Fernando", "QA Analyst", "Quality Assurance", 5),
            ],
        )
