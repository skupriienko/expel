"""Quickstart example: record and query an experience card in expel."""

from __future__ import annotations

from expel import ExpelDB


def main() -> None:
    with ExpelDB(":memory:") as db:
        db.record(
            card_id="EXP-001",
            title="SQL Injection Prevention",
            trigger="Dynamic SQL string interpolation",
            anti_pattern="f'SELECT * FROM users WHERE id = {user_id}'",
            corrective_invariant="Always use parameterized placeholders 'WHERE id = ?'",
            tags=["sql", "security", "cwe-89"],
        )
        matches = db.query("SQL injection", limit=3)
        for m in matches:
            print(f"[{m['id']}] {m['title']} -> {m['corrective_invariant']}")


if __name__ == "__main__":
    main()
