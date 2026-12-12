"""Unit tests for expel core database operations."""

from __future__ import annotations

from pathlib import Path

import pytest

from expel import ExpelDB, __version__


def test_version_matches_expected() -> None:
    assert __version__ == "1.1.2"


def test_record_normalizes_id_and_tags_list() -> None:
    with ExpelDB(":memory:") as db:
        cid = db.record(
            card_id="  exp-001 ",
            title="Timeout bug",
            trigger="HTTP call",
            anti_pattern="No timeout",
            corrective_invariant="Pass timeout=15",
            tags=["http", "  cwe-400 ", ""],
        )
        assert cid == "EXP-001"
        card = db.get_by_id("exp-001")
        assert card is not None
        assert card["tags"] == "http, cwe-400"


def test_record_upsert_updates_existing_card_without_duplicate() -> None:
    with ExpelDB(":memory:") as db:
        db.record("EXP-1", "Old", "Trig", "Anti", "Fix1", "a")
        db.record("EXP-1", "New", "Trig2", "Anti2", "Fix2", "b")
        assert db.count() == 1
        card = db.get_by_id("EXP-1")
        assert card is not None
        assert card["title"] == "New"
        assert card["corrective_invariant"] == "Fix2"


def test_query_empty_or_whitespace_returns_empty() -> None:
    with ExpelDB(":memory:") as db:
        db.record("EXP-1", "Title", "Trig", "Anti", "Fix")
        assert db.query("") == []
        assert db.query("   \t\n  ") == []


def test_query_rejects_non_positive_limit() -> None:
    with ExpelDB(":memory:") as db:
        with pytest.raises(ValueError, match="limit must be >= 1"):
            db.query("anything", limit=0)
        with pytest.raises(ValueError, match="limit must be >= 1"):
            db.query("anything", limit=-3)


def test_query_like_fallback_escapes_wildcards() -> None:
    with ExpelDB(":memory:") as db:
        db.record("EXP-PCT", "100% CPU", "100% usage", "busy loop", "sleep")
        db.record("EXP-OTHER", "Normal CPU", "normal", "none", "ok")

        # Punctuation-only / wildcard-containing query falls back to LIKE; % must not match all rows
        res_pct = db.query("100%", limit=10)
        assert [r["id"] for r in res_pct] == ["EXP-PCT"]

        res_only_pct = db.query("%", limit=10)
        assert [r["id"] for r in res_only_pct] == ["EXP-PCT"]

        res_only_underscore = db.query("_", limit=10)
        assert res_only_underscore == []


def test_query_respects_limit() -> None:
    with ExpelDB(":memory:") as db:
        for i in range(10):
            db.record(f"EXP-{i}", f"Subprocess hang {i}", "hang", "no timeout", "set timeout")
        res = db.query("subprocess", limit=3)
        assert len(res) == 3


def test_get_by_id_missing_and_blank() -> None:
    with ExpelDB(":memory:") as db:
        assert db.get_by_id("MISSING") is None
        assert db.get_by_id("   ") is None


def test_context_manager_persists_to_disk(tmp_path: Path) -> None:
    db_file = tmp_path / "mem.db"
    with ExpelDB(db_file) as db:
        db.record("EXP-99", "Disk Test", "trig", "anti", "fix", "disk")

    with ExpelDB(db_file) as db2:
        assert db2.count() == 1
        assert db2.get_by_id("EXP-99") is not None


def test_record_accepts_none_and_string_tags() -> None:
    with ExpelDB(":memory:") as db:
        db.record("EXP-A", "A", "T", "AP", "CI", tags=None)
        db.record("EXP-B", "B", "T", "AP", "CI", tags="  alpha, beta  ")
        card_a = db.get_by_id("EXP-A")
        card_b = db.get_by_id("EXP-B")
        assert card_a is not None and card_a["tags"] == ""
        assert card_b is not None and card_b["tags"] == "alpha, beta"


def test_fts_special_punctuation_does_not_crash() -> None:
    with ExpelDB(":memory:") as db:
        db.record("EXP-SYN", "Quote ' and * syntax", "syntax", "bad", "good")
        res = db.query("Quote ' * ()", limit=5)
        assert len(res) == 1


def test_count_empty_db() -> None:
    with ExpelDB(":memory:") as db:
        assert db.count() == 0
