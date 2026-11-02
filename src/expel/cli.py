"""CLI interface for expel."""
import argparse
import json
import sys
from pathlib import Path
from expel.db import ExpelDB

DEFAULT_DB = Path.home() / ".expel" / "expel.db"

def main() -> None:
    parser = argparse.ArgumentParser(
        description="expel: SQLite FTS5 Experiential Error Distillation & Self-Correction Memory"
    )
    parser.add_argument("--db", default=str(DEFAULT_DB), help="Path to SQLite memory database")
    subparsers = parser.add_subparsers(dest="command", required=True)

    q_parser = subparsers.add_parser("query", help="Search past experiences and anti-patterns")
    q_parser.add_argument("query_str", help="Search query (error symptom, tool, API)")
    q_parser.add_argument("--limit", type=int, default=5, help="Max results")

    rec_parser = subparsers.add_parser("record", help="Record a new failure experience")
    rec_parser.add_argument("--id", required=True, help="Card ID e.g. EXP-001")
    rec_parser.add_argument("--title", required=True, help="Short title")
    rec_parser.add_argument("--trigger", required=True, help="Trigger condition or error symptom")
    rec_parser.add_argument("--anti-pattern", required=True, help="What went wrong")
    rec_parser.add_argument("--fix", required=True, help="Corrective invariant or solution")
    rec_parser.add_argument("--tags", default="", help="Comma-separated tags")

    stats_parser = subparsers.add_parser("stats", help="Database statistics")

    args = parser.parse_args()
    Path(args.db).parent.mkdir(parents=True, exist_ok=True)
    db = ExpelDB(args.db)

    if args.command == "query":
        results = db.query(args.query_str, limit=args.limit)
        if not results:
            print(f"No prior experience matches for '{args.query_str}'. Safe to proceed.")
            sys.exit(0)
        print(f"\n🧠 Found {len(results)} past experience card(s):")
        for r in results:
            print(f"\n[{r['id']}] {r['title']} (Tags: {r['tags']})")
            print(f"  • Trigger:    {r['trigger_condition']}")
            print(f"  • Anti-Pattern: {r['anti_pattern']}")
            print(f"  • Corrective:   {r['corrective_invariant']}")
    elif args.command == "record":
        db.record(args.id, args.title, args.trigger, args.anti_pattern, args.fix, args.tags)
        print(f"Successfully recorded experience {args.id}: '{args.title}'")
    elif args.command == "stats":
        print(f"Total recorded experiences: {db.count()} in {args.db}")

if __name__ == "__main__":
    main()
