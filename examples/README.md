# Examples

Run any example from the repository root with `PYTHONPATH=src`:

- `01_quickstart.py`: Records an experience card in memory and queries it via FTS5.
- `02_real_world_pipeline.py`: Persists cards to a WAL-mode SQLite file and queries by keyword and ID.
- `03_edge_cases_and_benchmark.py`: Tests escaped `LIKE` wildcards (`%`, `_`) and benchmarks 500 inserts + 50 queries.
