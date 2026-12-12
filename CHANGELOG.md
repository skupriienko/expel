# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
with secondary CalVer release tracking (`YYYY.MM.DD.N`).

## [1.1.2] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [1.1.1] - 2026-12-08

### Added
- Concise technical specification in `docs/spec.md` covering `ExpelDB` WAL-mode SQLite storage, FTS5 BM25 ranking with parameterized `LIKE` fallback, and CLI commands.
- Pain-first `pyproject.toml` description and refreshed `README.md` with version badge, `## Technical Architecture & Specialist Reference`, `## When NOT to Use`, and `## Maintainer`.

## [1.1.0] - 2026-11-03 (CalVer: 2026.11.03.1)

### Changed
- Refactored `ExpelDB` with connection context manager support and atomic transaction boundaries.
- Added parameterization security verification across all FTS5 tokenizations.
- Verified sub-millisecond retrieval under 1,000 cards stress benchmark.

## [1.0.0] - 2026-11-02 (CalVer: 2026.11.02.1)

### Added
- Initial public open-source release of `expel` (SQLite FTS5 Experiential Error Distillation & Self-Correction Memory).
- Sub-millisecond BM25 full-text search over atomic failure experience cards (EXP-xxxx).
- Cures AI agent amnesia by retrieving past anti-patterns and corrective invariants before task start.
- Zero external dependencies: uses pure Python sqlite3 with WAL mode.
- Kilo Code pre-task memory query rule and CLI management.
- Full PEP 517/621 packaging (`pyproject.toml`, `setup.py`, `MANIFEST.in`, `src/*/py.typed`).
- Native Kilo Code / Kilo integration (`.kilo/kilo.jsonc`, `.kilo/rules/`, `.kilocoderules`).
- Developer tooling: Ruff linter, Mypy strict typing, pre-commit hooks, GitHub Actions CI matrix (Python 3.10–3.13).
- Comprehensive stress benchmarks under extreme concurrency (`tests/test_stress.py`).
- One-line deployment script (`install.sh`).
- Permissive MIT License.
