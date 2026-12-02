# Architecture and Rationale

## 1. CS / OS / Database Fundamentals
`expel` stores failure post-mortems in a relational SQLite table (`experiences`) paired with an `FTS5` virtual table (`experiences_fts`) using Write-Ahead Logging (`PRAGMA journal_mode = WAL`) for concurrent read/write throughput.

## 2. Threat Model & Failure Modes
1. **Multi-turn Agent Amnesia:** Coding agents repeat identical mistakes across sessions unless corrective invariants are indexed by symptom.
2. **CWE-89 SQL Injection & FTS5 Syntax Errors:** Raw user/agent queries containing quotes, operators, or `LIKE` wildcards (`%`, `_`) can break FTS5 `MATCH` or broaden `LIKE` scans.
3. **Unbounded Result Sets:** `limit <= 0` in SQLite `LIMIT` behaves as no limit (`-1`) or empty, violating caller expectations.

## 3. Engineering Trade-off & Design Choice
We chose embedded SQLite FTS5 over an external vector database so failure memory works offline with zero external services, deterministic BM25 ranking, and single-file portability.

## 4. Language Runtime & Stdlib Implementation
- `ExpelDB.query()` sanitizes tokens for FTS5 `MATCH`, catches `sqlite3.OperationalError`, and falls back to parameterized `LIKE ? ESCAPE '\'` with `\`, `%`, and `_` escaped.
- `limit < 1` raises `ValueError` before executing any query.

## 5. Use Cases & Edge Cases
- Upserts normalize `card_id` via `.strip().upper()` and keep `experiences` and `experiences_fts` synchronized inside a single transaction.
- `get_by_id()` provides exact O(log N) primary-key lookup for CLI `--id` queries.
