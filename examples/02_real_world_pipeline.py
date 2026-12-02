"""Real-world pipeline: persistent WAL SQLite store and exact ID lookup."""

from __future__ import annotations

import tempfile
from pathlib import Path

from expel import ExpelDB


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db_file = Path(tmp) / "agent_memory.db"
        with ExpelDB(db_file) as db:
            db.record(
                card_id="EXP-042",
                title="Subprocess Unbounded Hang",
                trigger="External HTTP or CLI call without timeout",
                anti_pattern="subprocess.run(cmd) without timeout",
                corrective_invariant="Always pass timeout=15..30 and check returncode",
                tags="subprocess,cwe-400",
            )
            db.record(
                card_id="EXP-043",
                title="Shell Injection",
                trigger="Passing raw string command to OS shell",
                anti_pattern="Invoking subprocess with shell execution enabled",
                corrective_invariant="Pass list[str] arguments directly",
                tags="subprocess,cwe-78",
            )

        with ExpelDB(db_file) as db:
            card = db.get_by_id("EXP-042")
            print(f"Total cards: {db.count()}, Loaded: {card['title'] if card else None}")
            for hit in db.query("subprocess timeout", limit=5):
                print(f" - {hit['id']}: {hit['corrective_invariant']}")


if __name__ == "__main__":
    main()
