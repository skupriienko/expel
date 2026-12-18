"""Integration tests for expel CLI and SQLite persistence."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def _run_cli(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    src_dir = str(Path(__file__).resolve().parents[2] / "src")
    env["PYTHONPATH"] = f"{src_dir}{os.pathsep}{env.get('PYTHONPATH', '')}"
    return subprocess.run(
        [sys.executable, "-m", "expel.cli", *args],
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_record_query_id_and_list_aliases(tmp_path: Path) -> None:
    db_path = tmp_path / "expel.db"

    rec = _run_cli(
        [
            "--db",
            str(db_path),
            "record",
            "--id",
            "EXP-042",
            "--title",
            "Subprocess Unbounded Hang",
            "--trigger",
            "External HTTP call",
            "--anti-pattern",
            "No timeout",
            "--corrective",
            "Always set timeout=15",
            "--tags",
            "subprocess,timeout",
        ],
        tmp_path,
    )
    assert rec.returncode == 0
    assert "EXP-042" in rec.stdout

    # Also test --fix alias
    rec2 = _run_cli(
        [
            "--db",
            str(db_path),
            "record",
            "--id",
            "EXP-043",
            "--title",
            "SQL Injection",
            "--trigger",
            "f-string SQL",
            "--anti-pattern",
            "String interpolation",
            "--fix",
            "Use parameterized queries",
        ],
        tmp_path,
    )
    assert rec2.returncode == 0

    q_id = _run_cli(
        ["--db", str(db_path), "query", "--id", "EXP-042", "--mode", "compact"], tmp_path
    )
    assert q_id.returncode == 0
    assert "[EXP-042]" in q_id.stdout
    assert "Always set timeout=15" in q_id.stdout

    q_kw = _run_cli(["--db", str(db_path), "query", "SQL injection"], tmp_path)
    assert q_kw.returncode == 0
    assert "[EXP-043]" in q_kw.stdout

    ls = _run_cli(["--db", str(db_path), "list"], tmp_path)
    assert ls.returncode == 0
    assert "Total recorded experiences: 2" in ls.stdout

    st = _run_cli(["--db", str(db_path), "stats"], tmp_path)
    assert st.returncode == 0
    assert "Total recorded experiences: 2" in st.stdout
