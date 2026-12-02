"""Edge cases and throughput benchmark for expel."""

from __future__ import annotations

import time

from expel import ExpelDB


def main() -> None:
    with ExpelDB(":memory:") as db:
        t0 = time.perf_counter()
        for i in range(500):
            db.record(
                card_id=f"EXP-{i:04d}",
                title=f"100% CPU loop_{i}",
                trigger=f"Worker {i % 5} spun",
                anti_pattern="Unbounded retry loop",
                corrective_invariant="Use exponential backoff with max_retries",
                tags="reliability",
            )
        t_insert = time.perf_counter() - t0

        # Wildcard characters '%' and '_' are escaped in LIKE fallback
        pct_hits = db.query("100%", limit=5)
        t1 = time.perf_counter()
        for _ in range(50):
            db.query("exponential backoff", limit=5)
        t_query = time.perf_counter() - t1

        print(f"Inserted 500 cards in {t_insert:.4f}s; 50 FTS5 queries in {t_query:.4f}s")
        print(f"Escaped wildcard query '100%' returned {len(pct_hits)} exact matches")


if __name__ == "__main__":
    main()
