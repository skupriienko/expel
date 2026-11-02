"""expel — SQLite FTS5 Experiential Error Distillation & Memory."""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

class ExpelDB:
    """Manages failure memory and anti-pattern lookup using SQLite FTS5."""

    def __init__(self, db_path: Path | str = ":memory:") -> None:
        self.db_path = str(db_path)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode = WAL;")
        self.conn.execute("PRAGMA synchronous = NORMAL;")
        self.init_db()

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
        tags: List[str] | str = "",
    ) -> str:
        """Records an atomic failure card."""
        tags_str = ", ".join(tags) if isinstance(tags, list) else str(tags)
        now = time.time()
        with self.conn:
            self.conn.execute("""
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
            """, (card_id, title, tags_str, trigger, anti_pattern, corrective_invariant, now))

            self.conn.execute("DELETE FROM experiences_fts WHERE id = ?", (card_id,))
            self.conn.execute("""
                INSERT INTO experiences_fts (
                    id, title, tags, trigger_condition, anti_pattern, corrective_invariant
                ) VALUES (?, ?, ?, ?, ?, ?);
            """, (card_id, title, tags_str, trigger, anti_pattern, corrective_invariant))
        return card_id

    def query(self, search_text: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Queries failure memory using FTS5 with fallback to substring match."""
        safe_q = re.sub(r"[^\w\s]", " ", search_text).strip()
        tokens = [f'"{tok}"' for tok in safe_q.split() if tok]
        fts_query = " OR ".join(tokens) if tokens else "*"

        cur = self.conn.execute("""
            SELECT e.*, rank
            FROM experiences_fts fts
            JOIN experiences e ON fts.id = e.id
            WHERE experiences_fts MATCH ?
            ORDER BY rank
            LIMIT ?;
        """, (fts_query, limit))
        rows = cur.fetchall()

        if not rows:
            pat = f"%{search_text}%"
            cur = self.conn.execute("""
                SELECT *, 0 as rank FROM experiences
                WHERE id LIKE ? OR title LIKE ? OR trigger_condition LIKE ? OR anti_pattern LIKE ? OR corrective_invariant LIKE ?
                LIMIT ?;
            """, (pat, pat, pat, pat, pat, limit))
            rows = cur.fetchall()

        return [dict(r) for r in rows]

    def count(self) -> int:
        cur = self.conn.execute("SELECT COUNT(*) FROM experiences;")
        return cur.fetchone()[0]
