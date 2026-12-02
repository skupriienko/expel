# Usage and Examples

## CLI Commands

```bash
expel record --id EXP-042 --title "Subprocess Hang" --trigger "HTTP call" --anti-pattern "No timeout" --corrective "Pass timeout=15" --tags "subprocess,timeout"
expel query "subprocess timeout" --limit 5
expel query --id EXP-042 --mode compact
expel list
```

## Python API

```python
from expel import ExpelDB

with ExpelDB("memory.db") as db:
    db.record("EXP-001", "Title", "Trigger", "Anti-pattern", "Corrective", ["tag1"])
    hits = db.query("Trigger", limit=3)
    exact = db.get_by_id("EXP-001")
```
