"""Command line interface for the video engine.

Commands
--------
probe         : real environment probe (ffmpeg, blender, chromium/playwright chain, node)
capabilities  : probe + evidence-backed capability table; optionally save JSON
validate      : structural/continuity validation of a production job
coverage      : can this plan actually be produced? (plan -> capability mapping)
qc            : metadata inspection of an encoded delivery

Exit codes are meaningful: 0 = pass, 1 = findings/blockers, 2 = usage error.
"""
from __future__ import annotations

import argparse
import json
import sys

from .capabilities import CapabilityError, default_catalog, probe_environment
from .continuity import validate_job
from .models import ProductionJob
from .planning import assess, explain


def _book(args):
    book = default_catalog(args.root)
    book.probe()
    return book


def _coverage(args):
    job = ProductionJob.load(args.job)
    book = _book(args)
    result = assess(job, book, minimum=args.minimum)
    result["capabilities"] = {
        name: book.get(name).status
        for name in result["requirements"]
        if name in book.capabilities
    }
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="video-engine")
    sub = parser.add_subparsers(dest="command", required=True)

    probe = sub.add_parser("probe", help="probe the real render/media environment")
    probe.add_argument("--root", default=".")
    probe.add_argument("--json", action="store_true")

    caps = sub.add_parser("capabilities", help="evidence-backed capability table")
    caps.add_argument("--root", default=".")
    caps.add_argument("--minimum", default="runnable")
    caps.add_argument("--save", default=None, help="write the capability book as JSON")
    caps.add_argument("--json", action="store_true")

    validate = sub.add_parser("validate", help="validate continuity of a production job")
    validate.add_argument("job")
    validate.add_argument("--strict", action="store_true", help="also require plan capability coverage")
    validate.add_argument("--minimum", default="runnable")
    validate.add_argument("--root", default=".")

    coverage = sub.add_parser("coverage", help="map a plan onto real capabilities")
    coverage.add_argument("job")
    coverage.add_argument("--root", default=".")
    coverage.add_argument("--minimum", default="runnable")
    coverage.add_argument("--json", action="store_true")

    qc = sub.add_parser("qc", help="inspect an encoded delivery")
    qc.add_argument("video")

    explain = sub.add_parser("explain", help="compile a research dossier into an ordered explanation plan")
    explain.add_argument("dossier")
    explain.add_argument("--root", default=".")
    explain.add_argument("--minimum", default="runnable")
    explain.add_argument("--json", action="store_true")
    explain.add_argument("--save", default=None, help="write the compiled plan as JSON")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "probe":
        report = probe_environment(args.root)
        payload = {
            "python": report["python"],
            "targets": report["targets"],
            # legacy keys kept so existing scripts keep working
            "available": report["targets"]["ffmpeg"]["ok"],
            "ffmpeg": report["targets"]["ffmpeg"]["checks"].get("ffmpeg"),
            "ffprobe": report["targets"]["ffmpeg"]["checks"].get("ffprobe"),
        }
        print(json.dumps(payload, indent=2))
        return 0

    if args.command == "capabilities":
        book = _book(args)
        if args.save:
            book.save(args.save)
        payload = book.to_dict()
        payload["summary"] = book.summary()
        payload["minimum"] = args.minimum
        payload["blockers"] = book.blockers(book.capabilities, minimum=args.minimum)
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            print(book.table())
            print()
            print("summary:", json.dumps(book.summary()))
            if payload["blockers"]:
                print(f"below '{args.minimum}':", ", ".join(b["capability"] for b in payload["blockers"]))
            for name in book.names():
                capability = book.get(name)
                if capability.limitations:
                    print(f"  - {name}: {capability.limitations[0]}")
        return 0

    if args.command == "validate":
        job = ProductionJob.load(args.job)
        errors = validate_job(job)
        payload: dict = {"job_id": job.job_id, "shots": len(job.shots), "errors": errors}
        blocked = False
        if args.strict:
            book = _book(args)
            result = assess(job, book, minimum=args.minimum)
            payload["coverage"] = {
                "status": result["status"],
                "blockers": result["blockers"],
            }
            blocked = result["status"] != "ready"
        payload["status"] = "fail" if (errors or blocked) else "pass"
        print(json.dumps(payload, indent=2))
        return 1 if (errors or blocked) else 0

    if args.command == "coverage":
        result = _coverage(args)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(explain(result))
        return 1 if result["status"] != "ready" else 0

    if args.command == "explain":
        from .explain import Dossier, DossierError, compile_explanation, explain_plan

        try:
            dossier = Dossier.load(args.dossier)
        except (DossierError, OSError) as error:
            print(json.dumps({"status": "unreadable", "error": str(error)}, indent=2))
            return 2
        book = _book(args)
        plan = compile_explanation(dossier, book, minimum=args.minimum)
        if args.save:
            from pathlib import Path

            Path(args.save).parent.mkdir(parents=True, exist_ok=True)
            Path(args.save).write_text(json.dumps(plan.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if args.json:
            print(json.dumps(plan.to_dict(), indent=2, ensure_ascii=False))
        else:
            print(explain_plan(plan))
        return 0 if (plan.valid and plan.producible) else 1

    if args.command == "qc":
        from .qc import inspect_delivery

        result = inspect_delivery(args.video)
        print(json.dumps(result, indent=2))
        return 0 if result["status"] == "pass" else 1

    raise SystemExit(2)  # pragma: no cover - argparse enforces the command set

if __name__ == "__main__":  # python -m video_engine.cli
    raise SystemExit(main())
