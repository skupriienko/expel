"""CLI interface for expel."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from expel.db import ExpelDB

DEFAULT_DB = Path.home() / ".expel" / "expel.db"


def _print_cards(results: list[dict[str, Any]], mode: str) -> None:
    print(f"\nFound {len(results)} past experience card(s):")
    for r in results:
        print(f"\n[{r['id']}] {r['title']} (Tags: {r['tags']})")
        if mode == "full":
            print(f"  * Trigger:      {r['trigger_condition']}")
            print(f"  * Anti-Pattern: {r['anti_pattern']}")
        print(f"  * Corrective:   {r['corrective_invariant']}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="expel: SQLite FTS5 Experiential Error Distillation & Self-Correction Memory"
    )
    parser.add_argument("--db", default=str(DEFAULT_DB), help="Path to SQLite memory database")
    subparsers = parser.add_subparsers(dest="command", required=True)

    q_parser = subparsers.add_parser("query", help="Search past experiences and anti-patterns")
    q_parser.add_argument("query_str", nargs="?", default=None, help="Search query")
    q_parser.add_argument("--id", dest="card_id", default=None, help="Exact card ID lookup")
    q_parser.add_argument("--limit", type=int, default=5, help="Max results")
    q_parser.add_argument(
        "--mode",
        choices=["compact", "full"],
        default="full",
        help="Output detail level",
    )

    rec_parser = subparsers.add_parser("record", help="Record a new failure experience")
    rec_parser.add_argument("--id", required=True, help="Card ID e.g. EXP-001")
    rec_parser.add_argument("--title", required=True, help="Short title")
    rec_parser.add_argument("--trigger", required=True, help="Trigger condition or error symptom")
    rec_parser.add_argument("--anti-pattern", required=True, help="What went wrong")
    rec_parser.add_argument(
        "--corrective",
        "--fix",
        dest="corrective",
        required=True,
        help="Corrective invariant or solution",
    )
    rec_parser.add_argument("--tags", default="", help="Comma-separated tags")

    subparsers.add_parser("list", aliases=["stats"], help="Database statistics")

    args = parser.parse_args()
    if args.command == "query" and not args.card_id and not args.query_str:
        q_parser.error("Provide a search query string or --id")

    Path(args.db).parent.mkdir(parents=True, exist_ok=True)
    with ExpelDB(args.db) as db:
        if args.command == "query":
            if args.card_id:
                card = db.get_by_id(args.card_id)
                results = [card] if card else []
            else:
                results = db.query(args.query_str, limit=args.limit)
            if not results:
                target = args.card_id or args.query_str
                print(f"No prior experience matches for '{target}'. Safe to proceed.")
                sys.exit(0)
            _print_cards(results, args.mode)
        elif args.command == "record":
            db.record(
                args.id,
                args.title,
                args.trigger,
                args.anti_pattern,
                args.corrective,
                args.tags,
            )
            print(f"Successfully recorded experience {args.id}: '{args.title}'")
        elif args.command in {"list", "stats"}:
            print(f"Total recorded experiences: {db.count()} in {args.db}")


if __name__ == "__main__":
    main()
