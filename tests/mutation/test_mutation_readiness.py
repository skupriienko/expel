"""Mutation testing readiness and sharp boundary tests for expel."""

from __future__ import annotations

from pathlib import Path

import pytest
import tomllib

from expel import ExpelDB


def test_mutmut_configuration_present() -> None:
    pyproj_path = Path(__file__).resolve().parents[2] / "pyproject.toml"
    cfg = tomllib.loads(pyproj_path.read_text(encoding="utf-8"))
    mut = cfg["tool"]["mutmut"]
    assert mut["paths_to_mutate"] == ["src/expel/"]
    assert mut["tests_dir"] == ["tests/"]
    assert "-m" in mut["pytest_add_cli_args_test_selection"]


def test_boundary_killers_for_limit_and_like_escaping() -> None:
    with ExpelDB(":memory:") as db:
        db.record("EXP-1", "alpha_beta", "trig", "anti", "fix")
        db.record("EXP-2", "alphaXbeta", "trig", "anti", "fix")

        # Exact limit=1 boundary
        assert len(db.query("alpha", limit=1)) == 1
        with pytest.raises(ValueError):
            db.query("alpha", limit=0)

        # LIKE underscore escape boundary: '_' must only match literal '_'
        res = db.query("_", limit=5)
        assert [r["id"] for r in res] == ["EXP-1"]
