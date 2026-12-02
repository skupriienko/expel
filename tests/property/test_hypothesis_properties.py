"""Property-based tests using Hypothesis for expel."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, invariant, rule

from expel import ExpelDB


@given(
    card_id=st.text(min_size=1, max_size=20).filter(lambda s: s.strip() != ""),
    title=st.text(min_size=1, max_size=50),
    query_str=st.text(min_size=0, max_size=40),
    limit=st.integers(min_value=1, max_value=20),
)
@settings(max_examples=80)
def test_query_never_exceeds_limit_and_handles_arbitrary_strings(
    card_id: str, title: str, query_str: str, limit: int
) -> None:
    with ExpelDB(":memory:") as db:
        norm = db.record(card_id, title, "trig", "anti", "fix", ["t1"])
        assert norm == card_id.strip().upper()
        res = db.query(query_str, limit=limit)
        assert len(res) <= limit


class ExpelStateMachine(RuleBasedStateMachine):
    def __init__(self) -> None:
        super().__init__()
        self.db = ExpelDB(":memory:")
        self.model: dict[str, str] = {}

    def teardown(self) -> None:
        self.db.close()

    @rule(
        cid=st.from_regex(r"EXP-[0-9]{1,3}", fullmatch=True),
        title=st.text(min_size=1, max_size=24),
    )
    def upsert_card(self, cid: str, title: str) -> None:
        norm = self.db.record(cid, title, "trig", "anti", "fix")
        self.model[norm] = title

    @rule(cid=st.from_regex(r"EXP-[0-9]{1,3}", fullmatch=True))
    def lookup_card(self, cid: str) -> None:
        got = self.db.get_by_id(cid)
        if cid in self.model:
            assert got is not None
            assert got["title"] == self.model[cid]
        else:
            assert got is None

    @invariant()
    def count_matches_model(self) -> None:
        assert self.db.count() == len(self.model)


TestExpelStateMachine = ExpelStateMachine.TestCase
