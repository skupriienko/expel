"""Dual-mode fuzz harness (atheris + pytest deterministic adversarial corpus)."""

from __future__ import annotations

import sys

import pytest

from expel import ExpelDB

try:
    import atheris  # type: ignore[import-not-found]
except ImportError:  # pragma: no cover
    atheris = None


def fuzz_one_input(data: bytes) -> None:
    """Fuzz target for ExpelDB.record and ExpelDB.query."""
    if atheris is not None:
        fdp = atheris.FuzzedDataProvider(data)
        cid = fdp.ConsumeUnicodeNoSurrogates(16) or "EXP-0"
        title = fdp.ConsumeUnicodeNoSurrogates(48)
        query = fdp.ConsumeUnicodeNoSurrogates(32)
    else:
        text = data.decode("utf-8", errors="ignore")
        cid = (text[:8] or "EXP-0").strip() or "EXP-0"
        title = text[8:32]
        query = text[32:64]

    with ExpelDB(":memory:") as db:
        db.record(cid, title, "trig", "anti", "fix", tags="fuzz")
        res = db.query(query, limit=5)
        assert len(res) <= 5


def _build_adversarial_corpus() -> list[bytes]:
    seeds: list[bytes] = [
        b"",
        b"%_\\'",
        b"\" OR 1=1 --",
        b"EXP-1\x00SELECT * FROM experiences;",
        b"NEAR/5 AND OR NOT () *",
    ]
    for i in range(300):
        seeds.append(bytes([(i * 53 + j * 19) % 256 for j in range((i % 48) + 1)]))
    return seeds


def test_fuzz_corpus_regression() -> None:
    corpus = _build_adversarial_corpus()
    assert len(corpus) >= 300
    for sample in corpus:
        fuzz_one_input(sample)


@pytest.mark.fuzz_long
def test_atheris_smoke_skip_unless_available() -> None:
    if atheris is None:
        pytest.skip("atheris not installed in current environment")
    atheris.Setup(sys.argv[:1], fuzz_one_input)
