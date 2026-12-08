# Expel Technical Specification (`docs/spec.md`)

**Storage Engine:** SQLite 3 (WAL mode + FTS5)  
**Package Version:** `1.1.1`

## 1. Overview

`expel` is a zero-dependency experiential error-distillation and self-correction memory store for AI coding agents. It persists compact failure cards (`EXP-xxxx`) in a local SQLite database with FTS5 BM25 ranking and parameterized `LIKE` fallback so agents retrieve relevant anti-patterns and corrective invariants across context compactions in sub-millisecond time.

## 2. Data Model (`db.py`)

Each experiential card stored in `ExpelDB` contains:
- `card_id`: Normalized uppercase identifier (e.g., `EXP-001`)
- `title`: Short failure summary
- `trigger`: Condition or context where the failure occurs
- `anti_pattern`: Observed broken pattern or root cause
- `corrective_invariant`: Actionable rule that prevents recurrence
- `tags`: List of searchable tags

## 3. Python API (`ExpelDB`)

- **Lifecycle:** Context manager (`with ExpelDB(path) as db:`) or explicit `.close()`, backed by WAL-mode SQLite with atomic transaction boundaries.
- `record(card_id, title, trigger, anti_pattern, corrective_invariant, tags=...)`: Upserts a failure card and updates the FTS5 index.
- `query(search_text, limit=5)`: Parameterized FTS5 BM25 search with escaped `LIKE` fallback for punctuation/token edge cases.
- `get_by_id(card_id)`: Exact primary-key lookup.
- `count()`: Returns total number of stored cards.

## 4. CLI (`cli.py`)

- `expel record --id <ID> --title <TITLE> --trigger <TRIGGER> --anti-pattern <ANTI> --corrective <FIX> [--tags ...]` (`--fix` alias supported)
- `expel query [QUERY] [--id ID] [--limit N] [--mode compact|full]`
- `expel list` (alias: `stats`)

## 5. Constraints & Security

- Pure Python stdlib (`sqlite3`), zero external runtime dependencies.
- All SQL queries and FTS5 tokenizations use parameterized placeholders (no string interpolation).
- Designed for local single-host WAL storage; not a distributed multi-host database or vector embedding store.
