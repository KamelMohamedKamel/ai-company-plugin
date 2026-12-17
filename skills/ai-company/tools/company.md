# Tool: company.py

Manages the `.company/` workspace: ledger, worker briefs and reports, review packages. Shipped as Markdown; extract it with the snippet in `SKILL.md` § Tools, then run the extracted `company.py`.

### `company.py`
~~~~python
"""Company workspace helper: ledger, briefs/reports folders and review packages.

Usage:
  python company.py init PROJECT [--plan PLAN.md]   create PROJECT/.company/ (git-ignored) + ledger
  python company.py log PROJECT "Task 3: complete (commits a1b2c3d..e4f5a6b, review clean)"
  python company.py status PROJECT [--lines 25]     ledger tail + next incomplete task hint
  python company.py review-package PROJECT BASE HEAD --name task-3
        writes commit list, stat and full diff (10 lines context) to
        PROJECT/.company/reviews/task-3.diff and prints the path

Briefs, reports and diffs travel between workers as files so they never bloat the lead's
context. Adapted from the ledger/review-package scripts of obra/superpowers (MIT).
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

SUBDIRS = ("briefs", "reports", "reviews")
# "Task 3: complete", "T3 dispatched", "task 3a: Dispatched ..."
TASK_RE = re.compile(r"(?:task\s*|t)(\w+):?\s+(complete|dispatched)\b", re.IGNORECASE)
NAME_RE = re.compile(r"^[\w.-]+$")


def workspace(project: Path) -> Path:
    return project / ".company"


def git(project: Path, *args: str) -> str:
    proc = subprocess.run(["git", *args], cwd=project, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", check=False)
    if proc.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout


def cmd_init(args: argparse.Namespace) -> int:
    project = Path(args.project).resolve()
    ws = workspace(project)
    for sub in SUBDIRS:
        (ws / sub).mkdir(parents=True, exist_ok=True)
    (ws / ".gitignore").write_text("*\n", encoding="utf-8")
    ledger = ws / "ledger.md"
    if ledger.exists():
        if args.plan:
            with ledger.open("a", encoding="utf-8") as fh:
                fh.write(f"Plan: {args.plan}\n")
        print(f"ledger exists, resuming: {ledger}")
    else:
        plan = args.plan or "(no plan yet)"
        ledger.write_text(f"# Company ledger: {project.name}, plan: {plan}\n"
                          f"Started: {dt.date.today().isoformat()}\n", encoding="utf-8")
        print(f"created {ledger}")
    print(ws)
    return 0


def cmd_log(args: argparse.Namespace) -> int:
    ledger = workspace(Path(args.project).resolve()) / "ledger.md"
    if not ledger.exists():
        sys.exit("no ledger: run `company.py init PROJECT` first")
    with ledger.open("a", encoding="utf-8") as fh:
        fh.write(args.line.rstrip() + "\n")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    ledger = workspace(Path(args.project).resolve()) / "ledger.md"
    if not ledger.exists():
        print("no ledger")
        return 1
    lines = ledger.read_text(encoding="utf-8").splitlines()
    complete = {m.group(1) for ln in lines if (m := TASK_RE.match(ln)) and m.group(2).lower() == "complete"}
    started = [m.group(1) for ln in lines if (m := TASK_RE.match(ln)) and m.group(2).lower() == "dispatched"]
    open_tasks = [t for t in dict.fromkeys(started) if t not in complete]
    rulings = sum("Ruling:" in ln for ln in lines)
    print(f"ledger: {len(lines)} lines | complete: {len(complete)} | "
          f"in flight: {', '.join(open_tasks) or 'none'} | rulings: {rulings}")
    print("\n".join(lines[-args.lines:]))
    return 0


def cmd_review_package(args: argparse.Namespace) -> int:
    if not NAME_RE.match(args.name) or args.name.startswith("."):
        sys.exit("--name may use letters, digits, '.', '-', '_' only (e.g. task-3-r1)")
    project = Path(args.project).resolve()
    out_dir = workspace(project) / "reviews"
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = f"{args.base}..{args.head}"
    body = [
        f"# Review package: {args.name}  ({rng})",
        "## Commits", git(project, "log", "--oneline", "--no-decorate", rng).rstrip() or "(none)",
        "## Stat", git(project, "diff", "--stat", rng).rstrip() or "(no changes)",
        "## Diff", git(project, "diff", f"-U{args.context}", rng).rstrip(),
    ]
    out = out_dir / f"{args.name}.diff"
    out.write_text("\n\n".join(body) + "\n", encoding="utf-8")
    print(out)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("project")
    p.add_argument("--plan")
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser("log")
    p.add_argument("project")
    p.add_argument("line")
    p.set_defaults(fn=cmd_log)
    p = sub.add_parser("status")
    p.add_argument("project")
    p.add_argument("--lines", type=int, default=25)
    p.set_defaults(fn=cmd_status)
    p = sub.add_parser("review-package")
    p.add_argument("project")
    p.add_argument("base")
    p.add_argument("head")
    p.add_argument("--name", required=True)
    p.add_argument("--context", type=int, default=10)
    p.set_defaults(fn=cmd_review_package)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    # Windows consoles/pipes default to cp1252, which cannot print emoji or arrows.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
~~~~
