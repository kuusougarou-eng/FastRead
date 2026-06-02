import sqlite3
import json
from pathlib import Path
from uuid import uuid4


class UserRepository:
    def __init__(self, sqlite_path: str) -> None:
        self.sqlite_path = sqlite_path
        self._ensure_schema()

    def upsert_from_clerk(
        self,
        clerk_user_id: str,
        email: str,
        free_monthly_doc_limit: int,
        free_monthly_chars_limit: int,
    ) -> dict:
        with self._connect() as conn:
            existing = conn.execute(
                "SELECT * FROM users WHERE clerk_user_id = ?",
                (clerk_user_id,),
            ).fetchone()
            if existing:
                conn.execute(
                    """
                    UPDATE users
                    SET email = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE clerk_user_id = ?
                    """,
                    (email, clerk_user_id),
                )
                return dict(
                    conn.execute(
                        "SELECT * FROM users WHERE clerk_user_id = ?",
                        (clerk_user_id,),
                    ).fetchone()
                )

            user_id = str(uuid4())
            conn.execute(
                """
                INSERT INTO users (
                    id, clerk_user_id, email, plan, subscription_status,
                    monthly_doc_limit, monthly_chars_limit, monthly_chars_used
                )
                VALUES (?, ?, ?, 'free', 'inactive', ?, ?, 0)
                """,
                (user_id, clerk_user_id, email, free_monthly_doc_limit, free_monthly_chars_limit),
            )
            return dict(
                conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
            )

    def _ensure_schema(self) -> None:
        path = Path(self.sqlite_path)
        if path.parent != Path("."):
            path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    clerk_user_id TEXT NOT NULL UNIQUE,
                    email TEXT NOT NULL,
                    stripe_customer_id TEXT NULL,
                    plan TEXT NOT NULL DEFAULT 'free',
                    subscription_status TEXT NOT NULL DEFAULT 'inactive',
                    monthly_doc_limit INTEGER NOT NULL DEFAULT 30,
                    monthly_chars_limit INTEGER NOT NULL DEFAULT 300000,
                    monthly_chars_used INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    source_type TEXT NOT NULL,
                    title TEXT NULL,
                    status TEXT NOT NULL DEFAULT 'queued',
                    char_count INTEGER NOT NULL DEFAULT 0,
                    estimated_seconds INTEGER NULL,
                    rsvp_json TEXT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
                """
            )
            self._ensure_column(conn, "documents", "rsvp_json", "TEXT NULL")

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.sqlite_path)
        conn.row_factory = sqlite3.Row
        return conn

    def update_monthly_chars_used(self, user_id: str, chars: int) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE users
                SET monthly_chars_used = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (chars, user_id),
            )

    def set_stripe_customer_id(self, user_id: str, stripe_customer_id: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE users
                SET stripe_customer_id = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (stripe_customer_id, user_id),
            )

    def update_subscription_plan(
        self,
        stripe_customer_id: str,
        plan: str,
        subscription_status: str,
        monthly_doc_limit: int,
        monthly_chars_limit: int,
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE users
                SET plan = ?,
                    subscription_status = ?,
                    monthly_doc_limit = ?,
                    monthly_chars_limit = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE stripe_customer_id = ?
                """,
                (
                    plan,
                    subscription_status,
                    monthly_doc_limit,
                    monthly_chars_limit,
                    stripe_customer_id,
                ),
            )

    @staticmethod
    def _ensure_column(conn: sqlite3.Connection, table: str, column: str, definition: str) -> None:
        columns = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
        if column not in columns:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


class DocumentRepository:
    def __init__(self, sqlite_path: str) -> None:
        self.sqlite_path = sqlite_path
        UserRepository(sqlite_path)

    def create_processed(
        self,
        user_id: str,
        source_type: str,
        title: str,
        char_count: int,
        estimated_seconds: int,
        rsvp: dict,
    ) -> str:
        document_id = str(uuid4())
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO documents (
                    id, user_id, source_type, title, status, char_count, estimated_seconds, rsvp_json
                )
                VALUES (?, ?, ?, ?, 'processed', ?, ?, ?)
                """,
                (
                    document_id,
                    user_id,
                    source_type,
                    title,
                    char_count,
                    estimated_seconds,
                    json.dumps(rsvp, ensure_ascii=False),
                ),
            )
        return document_id

    def list_for_user(self, user_id: str) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, source_type, title, status, char_count, estimated_seconds, created_at, updated_at
                FROM documents
                WHERE user_id = ?
                ORDER BY datetime(created_at) DESC
                """,
                (user_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def usage_for_user(self, user_id: str) -> dict:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) AS monthly_docs_used,
                    COALESCE(SUM(char_count), 0) AS monthly_chars_used
                FROM documents
                WHERE user_id = ?
                  AND strftime('%Y-%m', created_at) = strftime('%Y-%m', 'now')
                """,
                (user_id,),
            ).fetchone()
        return dict(row)

    def update_rsvp(self, user_id: str, document_id: str, rsvp: dict) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE documents
                SET rsvp_json = ?, updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ? AND id = ?
                """,
                (json.dumps(rsvp, ensure_ascii=False), user_id, document_id),
            )

    def get_for_user(self, user_id: str, document_id: str) -> dict | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT id, source_type, title, status, char_count, estimated_seconds, created_at, updated_at, rsvp_json
                FROM documents
                WHERE user_id = ? AND id = ?
                """,
                (user_id, document_id),
            ).fetchone()
        return dict(row) if row else None

    @staticmethod
    def decode_rsvp(row: dict) -> dict | None:
        raw = row.get("rsvp_json")
        if not raw:
            return None
        return json.loads(raw)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.sqlite_path)
        conn.row_factory = sqlite3.Row
        return conn

    @staticmethod
    def _ensure_column(conn: sqlite3.Connection, table: str, column: str, definition: str) -> None:
        columns = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
        if column not in columns:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
