# expel

[![Version: 1.1.1](https://img.shields.io/badge/version-1.1.1-blue.svg)](CHANGELOG.md)
[![CI](https://github.com/skupriienko/expel/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/expel/actions)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

AI coding agents repeat the same bugs across sessions when failure post-mortems vanish after context compaction. `expel` stores compact trigger, anti-pattern, and corrective-invariant cards in WAL-mode SQLite with FTS5 full-text ranking and parameterized `LIKE` fallback, retrieving relevant guardrails in under a millisecond.

## The Problem
AI coding agents repeat the same bugs across sessions when failure post-mortems vanish after context compaction.

## Quickstart

```bash
pip install -e .
expel record --id EXP-042 --title "Subprocess Hang" --trigger "External HTTP" --anti-pattern "No timeout" --corrective "Pass timeout=15"
expel query "subprocess hang"
expel query --id EXP-042
expel list
```

```python
from expel import ExpelDB

with ExpelDB("memory.db") as db:
    db.record(
        card_id="EXP-001",
        title="SQL Injection Prevention",
        trigger="Dynamic SQL string interpolation",
        anti_pattern="f'SELECT * FROM users WHERE id = {user_id}'",
        corrective_invariant="Always use parameterized placeholders 'WHERE id = ?'",
        tags=["sql", "security", "cwe-89"],
    )
    matches = db.query("SQL injection", limit=3)
    print(matches[0]["corrective_invariant"])
```

## CLI & Python API

| Surface | Signature / Command | Purpose |
| :--- | :--- | :--- |
| CLI | `expel record --id ... --corrective/--fix ...` | Upsert a failure card into SQLite + FTS5 |
| CLI | `expel query [QUERY] [--id ID] [--limit N] [--mode compact\|full]` | Search by FTS5/LIKE or exact card ID |
| CLI | `expel list` (alias: `stats`) | Print total recorded card count |
| Python | `ExpelDB.record(...)` | Upsert a card with normalized uppercase ID |
| Python | `ExpelDB.query(search_text, limit=5)` | Ranked FTS5 search with escaped `LIKE` fallback |
| Python | `ExpelDB.get_by_id(card_id)` | Exact primary-key card lookup |
| Python | `ExpelDB.count()` | Return total number of stored cards |

## Technical Architecture & Specialist Reference

See [docs/spec.md](docs/spec.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), and [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md) for the formal specification, FMEA controls, and memory-substrate comparison. `ExpelDB` stores normalized `EXP-xxxx` cards in WAL-mode SQLite (`sqlite3`) with an FTS5 virtual table for BM25 ranking and a parameterized `LIKE` fallback when punctuation or token edge cases bypass FTS5.

## Testing & Verification

```bash
pytest -q -W error --cov=expel --cov-branch tests/
ruff check src tests examples
mypy --strict src/expel
bandit -q -r src/expel
```

## Competitive Comparison Matrix

See [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md) for the memory-substrate comparison matrix.

| Dimension | `expel` (`v1.1.1`) | `Mem0` | `Graphiti` (Zep) | `Letta` (MemGPT) | `ExpeL` (AAAI 2024) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Write-time LLM cost | **$0** | High | Very High | Medium | High |
| Exact ID / CWE recall | **100% lexical** | Poor–Moderate | Moderate | Variable | Semantic |
| External daemons | **0 (SQLite WAL)** | Vector/graph DB | Graph DB | Runtime server | Research env |
| Sub-ms local hook query | **Yes** | Network | Network | Runtime | Embedding |

## When NOT to Use

- Do not use `expel` for semantic vector embedding similarity search; it uses deterministic FTS5 lexical matching.
- Do not use it as a multi-writer distributed database across network hosts; it is backed by local SQLite WAL files.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

MIT © [Serhii Kupriienko](https://github.com/skupriienko)
