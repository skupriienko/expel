import time

from expel.db import ExpelDB


def test_stress_expel_fts5():
    with ExpelDB(":memory:") as db:
        # Insert 1,000 experience cards
        t0 = time.perf_counter()
        for i in range(1000):
            db.record(
                card_id=f"EXP-{i:04d}",
                title=f"Subprocess timeout issue {i}",
                trigger=f"Command timed out when calling service {i % 10}",
                anti_pattern="Unbounded blocking subprocess call",
                corrective_invariant=(
                    "Always pass timeout=15 to subprocess and set realistic headers"
                ),
                tags=f"timeout,subprocess,cwe-400,service-{i % 10}",
            )
        t_insert = time.perf_counter() - t0

        assert db.count() == 1000
        assert t_insert < 3.0, f"Insert took {t_insert}s (expected <3.0s)"

        # Query 100 times
        t1 = time.perf_counter()
        for _j in range(100):
            res = db.query("subprocess timeout service 5", limit=5)
            assert len(res) > 0
        t_query = time.perf_counter() - t1

        assert t_query < 3.0, f"100 queries took {t_query}s (expected <3.0s)"
