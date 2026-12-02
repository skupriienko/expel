"""expel — SQLite FTS5 Experiential Error Distillation & Memory."""

from __future__ import annotations

import re
import sqlite3
import time
from pathlib import Path
from typing import Any


class ExpelDB:
    """Manages failure memory and anti-pattern lookup using SQLite FTS5."""

    def __init__(self, db_path: Path | str = ":memory:") -> None:
        self.db_path = str(db_path)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode = WAL;")
        self.conn.execute("PRAGMA synchronous = NORMAL;")
        self.init_db()

    def __enter__(self) -> ExpelDB:
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    def close(self) -> None:
        """Safely close database connection."""
        if self.conn:
            self.conn.close()

    def init_db(self) -> None:
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS experiences (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    tags TEXT,
                    trigger_condition TEXT,
                    anti_pattern TEXT,
                    corrective_invariant TEXT,
                    updated_at REAL
                );
            """)
            self.conn.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS experiences_fts USING fts5(
                    id UNINDEXED,
                    title,
                    tags,
                    trigger_condition,
                    anti_pattern,
                    corrective_invariant
                );
            """)

    def record(
        self,
        card_id: str,
        title: str,
        trigger: str,
        anti_pattern: str,
        corrective_invariant: str,
        tags: list[str] | str | None = None,
    ) -> str:
        """Records an atomic failure card."""
        if tags is None:
            tags_str = ""
        elif isinstance(tags, list):
            tags_str = ", ".join(str(t).strip() for t in tags if str(t).strip())
        else:
            tags_str = str(tags).strip()

        clean_id = str(card_id).strip().upper()
        now = time.time()

        with self.conn:
            self.conn.execute(
                """
                INSERT INTO experiences (
                    id, title, tags, trigger_condition, anti_pattern, corrective_invariant, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    tags = excluded.tags,
                    trigger_condition = excluded.trigger_condition,
                    anti_pattern = excluded.anti_pattern,
                    corrective_invariant = excluded.corrective_invariant,
                    updated_at = excluded.updated_at;
            """,
                (clean_id, title, tags_str, trigger, anti_pattern, corrective_invariant, now),
            )

            self.conn.execute("DELETE FROM experiences_fts WHERE id = ?", (clean_id,))
            self.conn.execute(
                """
                INSERT INTO experiences_fts (
                    id, title, tags, trigger_condition, anti_pattern, corrective_invariant
                ) VALUES (?, ?, ?, ?, ?, ?);
            """,
                (clean_id, title, tags_str, trigger, anti_pattern, corrective_invariant),
            )
        return clean_id

    def query(self, search_text: str, limit: int = 5) -> list[dict[str, Any]]:
        """Queries failure memory using FTS5 with safe fallback to parameterized LIKE matching."""
        if limit < 1:
            raise ValueError("limit must be >= 1")
        if not search_text or not search_text.strip():
            return []

        safe_q = re.sub(r"[^\w\s]", " ", search_text).strip()
        tokens = [f'"{tok}"' for tok in safe_q.split() if tok]

        rows = []
        if tokens:
            fts_query = " OR ".join(tokens)
            try:
                cur = self.conn.execute(
                    """
                    SELECT e.*, rank
                    FROM experiences_fts fts
                    JOIN experiences e ON fts.id = e.id
                    WHERE experiences_fts MATCH ?
                    ORDER BY rank
                    LIMIT ?;
                """,
                    (fts_query, limit),
                )
                rows = cur.fetchall()
            except sqlite3.OperationalError:
                rows = []

        if not rows:
            escaped = (
                search_text.strip()
                .replace("\\", "\\\\")
                .replace("%", "\\%")
                .replace("_", "\\_")
            )
            pat = f"%{escaped}%"
            cur = self.conn.execute(
                """
                SELECT *, 0 as rank FROM experiences
                WHERE id LIKE ? ESCAPE '\\'
                   OR title LIKE ? ESCAPE '\\'
                   OR trigger_condition LIKE ? ESCAPE '\\'
                   OR anti_pattern LIKE ? ESCAPE '\\'
                   OR corrective_invariant LIKE ? ESCAPE '\\'
                LIMIT ?;
            """,
                (pat, pat, pat, pat, pat, limit),
            )
            rows = cur.fetchall()

        return [dict(r) for r in rows]

    def get_by_id(self, card_id: str) -> dict[str, Any] | None:
        """Fetch a single experience card by its normalized ID."""
        clean_id = str(card_id).strip().upper()
        if not clean_id:
            return None
        cur = self.conn.execute("SELECT * FROM experiences WHERE id = ?;", (clean_id,))
        row = cur.fetchone()
        return dict(row) if row else None

    def count(self) -> int:
        cur = self.conn.execute("SELECT COUNT(*) FROM experiences;")
        row = cur.fetchone()
        return int(row[0]) if row else 0
