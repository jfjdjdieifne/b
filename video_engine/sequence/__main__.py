"""Command line for the sequence planner.

    python -m video_engine.sequence plan --seconds 180 \
        --bank "Video Engine/02-references/reference-lab/data/technique_db_94cards.json" \
        --out out/sequence.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .grammar import Rules, load_bank, plan_robust


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m video_engine.sequence")
    sub = parser.add_subparsers(dest="command", required=True)
    plan_cmd = sub.add_parser("plan", help="plan a sequence and audit it")
    plan_cmd.add_argument("--seconds", type=float, required=True)
    plan_cmd.add_argument("--bank", required=True)
    plan_cmd.add_argument("--seed", type=int, default=7)
    plan_cmd.add_argument("--out", default=None)
    args = parser.parse_args(argv)

    bank = load_bank(args.bank)
    result = plan_robust(args.seconds, bank, rules=Rules(), seed=args.seed)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    audit = result["audit"]
    print(f"{audit['stats']['shots']} shots / {audit['stats']['seconds']}s "
          f"({audit['stats']['mean_shot_s']}s mean), "
          f"{audit['stats']['distinct_cards']} cards, "
          f"violations: {len(audit['violations'])}, attempts: {result['attempts']}")
    for violation in audit["violations"][:10]:
        print("  ", violation["code"], violation["message"])
    if args.out:
        print("wrote", args.out)
    return 0 if audit["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
