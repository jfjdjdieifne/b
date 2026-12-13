"""
cli.py — the three doors into the system.

  python -m studio.refintel.cli analyze <video> [--out DIR]     forensic pass
  python -m studio.refintel.cli plan    <brief.json> [--out]    editorial plan
  python -m studio.refintel.cli verify  [--out]                 marked self-test
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import analyze as A
from . import director, techbank


def _dump(obj, path):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")
    return p


def main(argv=None):
    ap = argparse.ArgumentParser(prog="studio.refintel")
    sub = ap.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("analyze")
    a.add_argument("video")
    a.add_argument("--out", default=None)

    p = sub.add_parser("plan")
    p.add_argument("brief")
    p.add_argument("--out", default=None)
    p.add_argument("--strict", action="store_true", help="fail if a beat has no feasible technique")

    b = sub.add_parser("batch")
    b.add_argument("folder", help="folder of reference videos")
    b.add_argument("--out", default=None)

    v = sub.add_parser("verify")
    v.add_argument("--out", default="/home/user/build/refintel_verify")

    args = ap.parse_args(argv)

    if args.cmd == "analyze":
        res = A.analyze(args.video)
        out = Path(args.out) if args.out else Path(args.video).with_suffix("")
        out = out if out.is_dir() or out.suffix == "" else out
        out = Path(str(out) + "_refintel") if not out.is_dir() else out
        out.mkdir(parents=True, exist_ok=True)
        _dump(res, out / "shot_event_graph.json")
        brief = {k: v for k, v in res["analysis"].items() if k != "shots"}
        brief["shots"] = [{kk: s[kk] for kk in ("shot", "t_in", "t_out", "dur", "camera",
                                                "in_transition", "out_transition")}
                          for s in res["analysis"]["shots"]]
        _dump(brief, out / "structure.json")
        print(f"[ok] {out/'shot_event_graph.json'}")
        st = res["analysis"]["structure"]
        print(f"     shots={st['shots']} cuts={len(res['analysis']['cuts'])} "
              f"mean_shot={st['mean_shot_s']}s cameras={st['camera_mix']}")
        return 0

    if args.cmd == "plan":
        brief = json.loads(Path(args.brief).read_text(encoding="utf-8"))
        bank = techbank.load_bank()
        plan = director.plan(brief, bank)
        out = Path(args.out) if args.out else Path(args.brief).with_suffix(".plan.json")
        _dump(plan, out)
        print(f"[ok] {out}  beats={len(plan['beats'])} "
              f"feasible={sum(1 for b in plan['beats'] if b['capability_status']=='ok')}")
        for b in plan["beats"]:
            print(f"     {b['id']:<14} {b['technique']:<28} {b['capability_status']}")
        if args.strict and any(b["capability_status"] != "ok" for b in plan["beats"]):
            return 2
        return 0

    if args.cmd == "batch":
        from . import mine
        folder = Path(args.folder)
        out = Path(args.out) if args.out else folder / "_refintel"
        out.mkdir(parents=True, exist_ok=True)
        vids = sorted([p for p in folder.iterdir()
                       if p.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm", ".avi")])
        if not vids:
            print(f"[!] no videos in {folder}")
            return 1
        all_c, graphs = [], {}
        for vpath in vids:
            g = A.analyze(str(vpath))
            (out / f"{vpath.stem}_graph.json").write_text(json.dumps(g, indent=2), encoding="utf-8")
            c = mine.mine(g, vpath.name)
            all_c += c
            graphs[vpath.name] = {"shots": g["analysis"]["structure"]["shots"],
                                  "cuts": len(g["analysis"]["cuts"]),
                                  "duration": g["media"]["duration"]}
            print(f"     {vpath.name}: {len(c)} candidate(s)")
        lib = {"schema": "reference-library/1", "videos": graphs,
               "candidates": all_c, "techniques": mine.summarize(all_c)}
        _dump(lib, out / "library.json")
        print(f"[ok] {out/'library.json'}  candidates={len(all_c)} "
              f"techniques={len(lib['techniques'])}")
        for k, v in lib["techniques"].items():
            print(f"     {k:<28} x{v['count']:<3} from {len(v['refs'])} ref(s)")
        return 0

    if args.cmd == "verify":
        from . import verify as V
        score = V.run_all(Path(args.out))
        _dump(score, Path(args.out) / "scorecard.json")
        print(json.dumps(score, indent=2)[:4000])
        return 0 if score["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
