# `expel` Architecture (`v1.1.1`)

`expel` is a zero-daemon, zero-LLM-write-cost **experiential failure-card store** built on WAL-mode SQLite (`sqlite3`) with an FTS5 virtual table for BM25 ranking and a parameterized `LIKE` fallback. It captures compact `trigger`, `anti_pattern`, and `corrective_invariant` records (`EXP-xxxx`) so AI coding agents retrieve relevant guardrails in under a millisecond across context compactions and fresh sessions.

## 1. Storage & Retrieval Pipeline

```text
  Agent Post-Mortem / CLI `expel record` / Python `ExpelDB.record(...)`
        |
        v  1. Normalize card_id (uppercase, e.g. EXP-042) + validate fields
  WAL-Mode SQLite Database (memory.db)
  +---------------------------------------------------------------+
  |  Primary Table: cards (id PK, title, trigger, anti_pattern,   |
  |                        corrective_invariant, tags)            |
  |  FTS5 Virtual Table: cards_fts (BM25 lexical ranking)         |
  +---------------------------------------------------------------+
        |
        v  2. Query Path (`ExpelDB.query(search_text, limit=5)`)
  +--> Exact ID?     --> get_by_id(card_id)   [O(log n) PK lookup]
  +--> FTS5 Match?   --> BM25 ranked results  [sub-ms lexical hit]
  +--> Edge/Punct?   --> Parameterized LIKE   [escaped fallback]
        |
        v  3. Compact Output (--mode compact|full)
  CLI `expel query`  |  Python list[dict]
```

## 2. Core Components & Real API Surface

| Surface | Signature / Command | Purpose | Invariant |
| :--- | :--- | :--- | :--- |
| **Database Class** | `expel.ExpelDB(path)` | Context-managed WAL-mode SQLite connection | Safe close on `__exit__` |
| **Upsert API** | `ExpelDB.record(card_id, title, trigger, anti_pattern, corrective_invariant, tags)` | Normalizes ID to uppercase and upserts card + FTS5 row | Idempotent on duplicate `card_id` |
| **Search API** | `ExpelDB.query(search_text, limit=5)` | Ranked FTS5 BM25 search with escaped `LIKE` fallback | Parameterized (zero SQL injection) |
| **Direct Lookup** | `ExpelDB.get_by_id(card_id)` | Exact primary-key lookup | `O(log n)` deterministic hit |
| **Count API** | `ExpelDB.count()` | Total recorded card count | Matches `cards` row count |
| **CLI Record** | `expel record --id ... --corrective/--fix ...` | Upserts a failure card from shell/hooks | Supports `--fix` alias |
| **CLI Query** | `expel query [QUERY] [--id ID] [--limit N] [--mode compact\|full]` | Retrieves ranked cards or exact ID | Compact mode saves context tokens |
| **CLI Stats** | `expel list` (alias: `stats`) | Prints total recorded card count | Zero mutation |

## 3. Why Parameterized `LIKE` Fallback Matters

SQLite FTS5 excels at BM25 keyword ranking on standard prose, yet punctuation-heavy queries (error codes like `EACCES`, flags like `--no-verify`, SQL snippets like `WHERE id = ?`, or CWE strings like `cwe-89`) can trigger FTS5 syntax errors or miss exact substring boundaries. Falling back automatically to a parameterized, wildcard-escaped `LIKE` query guarantees reliable retrieval without ever risking SQL injection (`CWE-89`).

## 4. AIAG-VDA FMEA Controls

| Failure Mode | Potential Effect | Severity | Detection / Control | Mitigation |
| :--- | :--- | :-: | :--- | :--- |
| SQL injection via query text (`CWE-89`) | Data leak or table corruption | Critical | Parameterized `?` placeholders only | Never interpolate user text into SQL |
| FTS5 syntax error on punctuation | Crashed `query()` call | High | Caught FTS5 parse error path | Automatic escaped `LIKE` fallback |
| Concurrent local reader/writer lock | Blocked agent hook lookup | Medium | SQLite WAL mode enabled | Concurrent readers never block writer |
| Context bloat from verbose cards | Ignored guardrails in prompt | Medium | `--mode compact` + `--limit N` | Retrieve top-K concise invariants |
| Duplicate ID casing (`exp-1` vs `EXP-1`) | Split card records | Low | Uppercase ID normalization in `record()` | Deterministic idempotent upsert |
| Missing `with` context exit | Unclosed DB handle | Low | `ExpelDB` implements `__enter__`/`__exit__` | Deterministic connection cleanup |
| External LLM/embedding outage | Memory unavailable | High | Pure local SQLite stdlib | Zero network or API dependency |
| Stale failure-card drift | Obsolete fix applied | Medium | Explicit `card_id` upsert & `tags` | Update card in place via `record()` |

## 5. Design Trade-Offs

- **Why SQLite FTS5 instead of vector embeddings?** Coding-agent failure cards depend on exact identifiers (exception names, flags, CWE codes, API paths). FTS5 BM25 delivers 100% deterministic exact recall with zero embedding latency and zero write-time LLM cost.
- **Why local WAL SQLite instead of a daemon?** Single-host coding agents benefit from an embedded zero-ops file (`memory.db`) that requires no Docker container, graph DB, or background process.
- **Why compact cards (`trigger`, `anti_pattern`, `corrective_invariant`)?** Distilling post-mortems into structured invariants avoids dumping raw multi-page stack traces into every future prompt.

## 6. Operational & Verification Suite

```bash
pytest -q -W error --cov=expel --cov-branch tests/
ruff check src tests examples
mypy --strict src/expel
bandit -q -r src/expel
```

- Branch-covered test suite enforced with `-W error`.
- Static security scanning via `bandit`.
- Strict typing via `mypy --strict src/expel`.

## 7. Packaging & Layout

- `pyproject.toml`: Python `>= 3.10` package configuration and `expel` CLI entrypoint.
- `src/expel/`: `ExpelDB` implementation, FTS5/LIKE query engine, and CLI runner.
- `docs/spec.md`: Formal specification and card schema contract.
- `tests/`: Unit and integration suite covering upsert, FTS5, `LIKE` fallback, and ID lookups.

## 8. Related Documentation

- [README.md](../README.md) — Quickstart, CLI & Python API table, and license.
- [COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md) — Comparison vs `ExpeL`, `Reflexion`, `Voyager`, `Mem0`, `Letta`, and `Graphiti` (Zep).

## 9. Extension Boundaries

- Do **not** add mandatory remote embedding APIs to the core package; keep `expel` 100% local and zero-daemon.
- Do **not** use `expel` as a multi-writer distributed database across networked hosts.
- Preserve parameterized SQLite queries across all new lookup methods to maintain `CWE-89` immunity.
- Keep `record()` idempotent on normalized uppercase `card_id` values.
- Maintain `--mode compact` compatibility for tight agent hook output budgets.
- Ensure `bandit` and `mypy --strict` stay completely clean on every commit.
- Verify punctuation-heavy edge queries (`CWE-89`, `--flag`, `SELECT *`) in regression tests whenever modifying query parsing.
- Keep `count()` and `list`/`stats` consistent with `cards` primary-table state.
- Avoid storing raw secrets, credentials, or PII inside failure cards.
- Preserve clean `with ExpelDB(...) as db:` lifecycle semantics across exceptions.
- Document any future schema column additions with non-destructive migrations.
- Keep cold CLI startup fast so `expel query` fits comfortably inside synchronous agent hooks.

## Additional Storage Invariants

- Primary table `cards` enforces unique uppercase `id` primary keys.
- FTS5 virtual table `cards_fts` stays synchronized with `cards` on every `record()`.
- WAL journaling supports concurrent local readers alongside one writer.
- Parameterized `?` bindings prevent SQL injection (`CWE-89`) on all inputs.
- Escaped `LIKE` fallback handles hyphenated CWE IDs, CLI flags, and punctuation.
- `--mode compact` strips verbose metadata to preserve agent prompt budgets.
- Zero background daemons or network sockets opened at runtime.
- Clean context-manager teardown guarantees zero leaked file descriptors.
- Compatible with Python `3.10+` standard library `sqlite3`.
- Deterministic ranking order for repeated identical queries.
