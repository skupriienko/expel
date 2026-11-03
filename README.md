# expel

[![CI](https://github.com/skupriienko/expel/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/expel/actions)
[![Kilo Code Compatible](https://img.shields.io/badge/Kilo%20Code-Compatible-6366f1.svg)](https://kilo.org)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code Style: Ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Types: Mypy](https://img.shields.io/badge/types-mypy-blue.svg)](https://mypy-lang.org/)

> **SQLite FTS5 Experiential Error Distillation & Self-Correction Memory for AI Agents**  
> Cures AI agent multi-turn amnesia. Stores failure post-mortems, anti-patterns, and corrective invariants with sub-millisecond full-text retrieval.

---

## 🚀 Key Highlights

- **SQLite FTS5 Full-Text Engine:** Sub-millisecond keyword and trigger condition queries across thousands of failure cards.
- **WAL Journaling & Parameterized Security:** Ultra-fast concurrent writes with strict SQL injection defense and transaction safety.
- **Token Efficiency:** Emits ultra-compact card summaries (~50 tokens per rule) preventing prompt bloating during retrieval.
- **Native AI Tooling Integration:** Official first-class configuration for **Kilo Code**, **Claude Code**, **Cursor**, **Windsurf**, and **GitHub Copilot**.
- **Determinism & Performance:** Benchmarked inserting 1,000 cards in <0.58s and executing 100 FTS5 queries in <0.15s.

---

## ⚡ Architecture & Workflow

```mermaid
flowchart TD
    Error["Agent Failure / Post-Mortem"] --> ExpelRecord["ExpelDB.record()"]
    ExpelRecord --> WAL[("SQLite WAL Store")]
    ExpelRecord --> FTS[("FTS5 Virtual Index")]
    
    NewTurn["New Agent Prompt / Task"] --> ExpelQuery["ExpelDB.query()"]
    FTS --> ExpelQuery
    ExpelQuery --> RankedRules["Top Anti-Patterns & Corrective Rules<br/>(~50 tokens/rule)"]
    RankedRules --> PromptContext["Injected Agent Context"]
```

---

## 📦 Installation

```bash
# Clone and install in editable mode
git clone https://github.com/skupriienko/expel.git
cd expel
bash install.sh
```

Or install via `pip`:
```bash
pip install -e .
```

---

## 🛠️ CLI Usage

```bash
# Query experience memory by keywords
expel query "subprocess timeout"

# Query specific card by ID
expel query --id EXP-001 --mode full

# Record an experience card
expel record \
  --id EXP-042 \
  --title "Subprocess Unbounded Hang" \
  --trigger "Blocking external network request" \
  --anti-pattern "subprocess.run without timeout parameter" \
  --corrective "Always set timeout=15 and verify returncode" \
  --tags "subprocess,security,timeout"

# List total experience cards
expel list
```

---

## 🐍 Python API

```python
from expel import ExpelDB

# Initialize in-memory or on disk
with ExpelDB("memory.db") as db:
    # Record an experience card
    db.record(
        card_id="EXP-001",
        title="SQL Injection Prevention",
        trigger="Dynamic SQL string interpolation",
        anti_pattern="f'SELECT * FROM users WHERE id = {user_id}'",
        corrective_invariant="Always use parameterized placeholders 'WHERE id = ?'",
        tags="sql,security,cwe-89",
    )

    # Query using FTS5
    matches = db.query("SQL injection", limit=3)
    for m in matches:
        print(f"[{m['id']}] {m['title']}: {m['corrective_invariant']}")
```

---

## 🤖 AI Tools Compatibility Matrix

| AI Environment | Integration Type | Path / Configuration |
| :--- | :--- | :--- |
| **Kilo / KiloCode** | Native Rules & Tools | `.kilo/kilo.jsonc` & `.kilo/rules/expel.md` |
| **Cursor** | Project Rules | `.cursorrules` / `.kilo/rules/` |
| **Claude Code** | CLI & Sub-loops | Direct tool call via `expel` |
| **Windsurf** | Agent Rules | `.windsurfrules` |
| **Aider / Copilot** | CLI Utilities | Standard shell execution |

---

## 🧪 Testing & Stress Benchmarks

```bash
# Run pytest stress test suite (1,000 cards & 100 FTS5 queries in <0.6s)
pytest -v tests/test_stress.py
```

---

## 📄 License

MIT © [Serhii Kupriienko](https://github.com/skupriienko)
