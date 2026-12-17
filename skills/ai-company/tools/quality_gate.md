# Tool: quality_gate.py

Detects the stack and runs lint, format, types, tests, security scans and design-token checks. Shipped as Markdown; extract it with the snippet in `SKILL.md` § Tools, then run the extracted `quality_gate.py`.

### `quality_gate.py`
~~~~python
"""Run every quality check a project supports and print a compact verdict table.

Usage:
  python quality_gate.py [PROJECT_DIR] [--fast] [--strict] [--cov-min 80]

Detects Python (pyproject.toml / requirements*.txt / setup.py), Node (package.json)
and static sites (index.html). Each check runs with full output saved to
PROJECT_DIR/.quality/<check>.log; only the table and the tail of failures are printed.

Results: PASS, FAIL, SKIP (tool not installed / not configured; NOT a pass).
Exit code 1 if any check FAILs (or, with --strict, if any required check SKIPs).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:
    tomllib = None


@dataclass
class Result:
    name: str
    status: str
    seconds: float = 0.0
    note: str = ""
    required: bool = True


def has_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def load_pyproject(root: Path) -> dict:
    path = root / "pyproject.toml"
    if not path.exists() or tomllib is None:
        return {}
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, OSError):
        return {}


def run(name: str, cmd: list[str], root: Path, logdir: Path, env: dict | None = None,
        required: bool = True, ok_codes: tuple[int, ...] = (0,)) -> Result:
    start = time.monotonic()
    log = logdir / f"{name.replace(' ', '_').replace('/', '-')}.log"
    try:
        proc = subprocess.run(cmd, check=False, cwd=root, capture_output=True, text=True,
                              encoding="utf-8", errors="replace",
                              env={**os.environ, **(env or {})}, timeout=1800)
    except FileNotFoundError:
        return Result(name, "SKIP", 0, f"`{cmd[0]}` not found", required)
    except subprocess.TimeoutExpired:
        return Result(name, "FAIL", time.monotonic() - start, "timed out after 30 min", required)
    output = f"$ {' '.join(cmd)}\n\n{proc.stdout}\n{proc.stderr}"
    log.write_text(output, encoding="utf-8")
    elapsed = time.monotonic() - start
    if proc.returncode in ok_codes:
        return Result(name, "PASS", elapsed, "", required)
    if name == "pytest" and proc.returncode == 5:
        return Result(name, "FAIL", elapsed, "no tests collected", required)
    tail = [ln for ln in output.strip().splitlines() if ln.strip()][-15:]
    return Result(name, "FAIL", elapsed, "\n".join(tail), required)


def python_checks(root: Path, logdir: Path, fast: bool, cov_min: int) -> list[Result]:
    py = sys.executable
    pyproject = load_pyproject(root)
    tool = pyproject.get("tool", {})
    results: list[Result] = []

    if has_module("ruff") or shutil.which("ruff"):
        base = [py, "-m", "ruff"] if has_module("ruff") else ["ruff"]
        results.append(run("ruff lint", base + ["check", "."], root, logdir))
        results.append(run("ruff format", base + ["format", "--check", "."], root, logdir))
    else:
        results.append(Result("ruff lint", "SKIP", note="not installed: ruff"))
        results.append(Result("ruff format", "SKIP", note="not installed: ruff"))

    raw = (root / "pyproject.toml").read_text(encoding="utf-8") if (root / "pyproject.toml").exists() else ""
    mypy_configured = ("mypy" in tool or "[tool.mypy]" in raw
                       or (root / "mypy.ini").exists() or (root / "setup.cfg").exists())
    if not mypy_configured:
        results.append(Result("mypy", "SKIP", note="no [tool.mypy] config", required=False))
    elif has_module("mypy"):
        results.append(run("mypy", [py, "-m", "mypy"], root, logdir))
    else:
        results.append(Result("mypy", "SKIP", note="not installed: mypy"))

    tests_exist = any((root / d).exists() for d in ("tests", "test")) or any(root.glob("test_*.py"))
    if not tests_exist:
        results.append(Result("pytest", "FAIL", note="no tests/ directory: every project ships tests"))
    elif has_module("pytest"):
        cmd = [py, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
        src = root / "src"
        if has_module("pytest_cov") and src.exists():
            cmd += [f"--cov={src}", "--cov-report=term-missing:skip-covered",
                    f"--cov-fail-under={cov_min}"]
        results.append(run("pytest", cmd, root, logdir, env={"QT_QPA_PLATFORM": "offscreen"}))
    else:
        results.append(Result("pytest", "SKIP", note="not installed: pytest"))

    if fast:
        return results

    target = "src" if (root / "src").exists() else "."
    if has_module("bandit"):
        excluded = ",".join(f"{prefix}{name}" for name in ("tests", ".venv", "venv", "node_modules")
                            for prefix in ("", "./"))
        results.append(run("bandit", [py, "-m", "bandit", "-q", "-ll", "-r", target, "-x", excluded],
                           root, logdir, required=False))
    else:
        results.append(Result("bandit", "SKIP", note="not installed: bandit", required=False))

    if has_module("pip_audit"):
        reqs = sorted(root.glob("requirements*.txt"))
        if "[project]" in raw:
            cmd = [py, "-m", "pip_audit", "."]
        elif reqs:
            cmd = [py, "-m", "pip_audit"] + [arg for r in reqs for arg in ("-r", r.name)]
        else:
            cmd = []
        if cmd:
            results.append(run("pip-audit", cmd, root, logdir, required=False))
        else:
            results.append(Result("pip-audit", "SKIP", note="no declared dependencies", required=False))
    else:
        results.append(Result("pip-audit", "SKIP", note="not installed: pip-audit", required=False))
    return results


def node_checks(root: Path, logdir: Path, fast: bool) -> list[Result]:
    npm = shutil.which("npm")
    if not npm:
        return [Result("npm", "SKIP", note="Node/npm not installed")]
    if not (root / "node_modules").exists():
        return [Result("npm", "SKIP", note="Node dependencies not installed yet")]
    scripts = json.loads((root / "package.json").read_text(encoding="utf-8")).get("scripts", {})
    wanted = ["lint", "typecheck", "test", "build"] if not fast else ["lint", "typecheck", "test"]
    results = []
    for name in wanted:
        if name in scripts:
            env = {"CI": "1"}
            results.append(run(f"npm {name}", [npm, "run", name, "--silent"], root, logdir, env=env))
        else:
            results.append(Result(f"npm {name}", "SKIP", note="no script in package.json", required=name in ("lint", "test")))
    if not fast:
        results.append(run("npm audit", [npm, "audit", "--audit-level=high", "--omit=dev"], root, logdir,
                           required=False))
    return results


def static_checks(root: Path) -> list[Result]:
    issues = []
    for page in sorted(root.glob("*.html")):
        text = page.read_text(encoding="utf-8", errors="replace").lower()
        missing = [tag for tag, probe in (("lang", "<html lang="), ("viewport", 'name="viewport"'),
                                           ("title", "<title>"), ("description", 'name="description"'),
                                           ("main landmark", "<main"), ("h1", "<h1"))
                   if probe not in text]
        if missing:
            issues.append(f"{page.name}: missing {', '.join(missing)}")
        if text.count("<h1") > 1:
            issues.append(f"{page.name}: more than one <h1>")
        for chunk in text.split("<img")[1:]:
            tag = chunk.split(">", 1)[0]
            if "alt=" not in tag:
                issues.append(f"{page.name}: <img> without alt")
                break
    if not issues:
        return [Result("html basics", "PASS", note="lang, viewport, title, description, main, single h1, img alt")]
    return [Result("html basics", "FAIL", note="\n".join(issues))]


def design_checks(root: Path, logdir: Path) -> list[Result]:
    design = root / "DESIGN.md"
    if not design.exists() or not design.read_text(encoding="utf-8").startswith("---"):
        return []
    tool = Path(__file__).resolve().parent / "design_tokens.py"
    results = [run("design lint", [sys.executable, str(tool), str(design), "--lint"], root, logdir)]
    outputs = []
    for path in list(root.rglob("tokens.css")) + list(root.rglob("tokens.py")):
        if any(part in {"node_modules", ".venv", "venv", "dist", "build"} for part in path.parts):
            continue
        head = path.read_text(encoding="utf-8", errors="replace")[:300]
        if "Generated from DESIGN.md by design_tokens.py" in head:
            outputs += ["--css" if path.suffix == ".css" else "--py", str(path)]
    if outputs:
        results.append(run("design tokens fresh", [sys.executable, str(tool), str(design), "--check", *outputs],
                           root, logdir))
    return results


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?", default=".")
    ap.add_argument("--fast", action="store_true", help="skip security/dependency audits and builds")
    ap.add_argument("--strict", action="store_true", help="treat a skipped required check as failure")
    ap.add_argument("--cov-min", type=int, default=80)
    args = ap.parse_args()

    root = Path(args.project).resolve()
    if not root.is_dir():
        print(f"not a directory: {root}")
        return 2
    logdir = root / ".quality"
    logdir.mkdir(exist_ok=True)
    (logdir / ".gitignore").write_text("*\n", encoding="utf-8")

    results: list[Result] = []
    stacks = []
    if (root / "pyproject.toml").exists() or any(root.glob("requirements*.txt")) or (root / "setup.py").exists():
        stacks.append("python")
        results += python_checks(root, logdir, args.fast, args.cov_min)
    if (root / "package.json").exists():
        stacks.append("node")
        results += node_checks(root, logdir, args.fast)
    if any(root.glob("*.html")):
        stacks.append("static-html")
        results += static_checks(root)
    design = design_checks(root, logdir)
    if design:
        stacks.append("design")
        results += design
    if not stacks:
        print(f"No Python, Node or HTML project detected in {root}")
        return 2

    print(f"## Quality gate: {root.name}  ({', '.join(stacks)})\n")
    print("| Check | Result | Time | Note |")
    print("|---|---|---|---|")
    icon = {"PASS": "✅ PASS", "FAIL": "❌ FAIL", "SKIP": "⚪ SKIP"}
    for r in results:
        summary = r.note.strip().splitlines()[-1].strip() if r.note.strip() else ""
        summary = summary.replace("|", "\\|")[:100]
        label = icon[r.status] + ("" if r.required else " (opt)")
        print(f"| {r.name} | {label} | {r.seconds:.1f}s | {summary} |")

    failures = [r for r in results if r.status == "FAIL"]
    skipped_required = [r for r in results if r.status == "SKIP" and r.required]
    for r in failures:
        if "\n" in r.note:
            print(f"\n### {r.name}: last lines (full log in .quality/)\n```\n{r.note}\n```")

    verdict_fail = bool(failures) or (args.strict and bool(skipped_required))
    print()
    if verdict_fail:
        print(f"**GATE: FAIL** ({len(failures)} failed, {len(skipped_required)} required skipped)")
    elif skipped_required:
        print(f"**GATE: PASS WITH GAPS**: {len(skipped_required)} required check(s) not run; install the tools to close the gap")
    else:
        print("**GATE: PASS**")
    return 1 if verdict_fail else 0


if __name__ == "__main__":
    # Windows consoles/pipes default to cp1252, which cannot print emoji or arrows.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
~~~~
