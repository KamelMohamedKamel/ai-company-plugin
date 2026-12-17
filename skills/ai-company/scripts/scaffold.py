#!/usr/bin/env python3
"""Create a production-shaped project skeleton from the company's templates.

Usage:
  python scaffold.py desktop     "Task Pad"      --out D:/projects
  python scaffold.py web-static  "Studio North"  --out .
  python scaffold.py web-fastapi "Acme Site"     --out .

Every project gets: tests, ruff/mypy config, GitHub Actions CI, README, CHANGELOG,
DESIGN.md (from the template), and the project memory files Agents.md, Status.md and
Decisions.md. Prints the next commands to run.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib
import re
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
design_tokens = importlib.import_module("design_tokens")

TOKEN_OUTPUTS = {
    "desktop": {"py": "src/__PKG__/ui/tokens.py"},
    "web-static": {"css": "css/tokens.css"},
    "web-fastapi": {"css": "src/__PKG__/static/css/tokens.css"},
}

SKILL_DIR = Path(__file__).resolve().parent.parent
SCAFFOLDS = SKILL_DIR / "assets" / "scaffolds"
DESIGN_TEMPLATE = SKILL_DIR / "assets" / "DESIGN.template.md"
TEXT_SUFFIXES = {".py", ".md", ".toml", ".txt", ".yml", ".yaml", ".html", ".css", ".js",
                 ".json", ".svg", ".xml", ".cfg", ".ini", ""}

SKIP_DIRS = {"__pycache__", ".ruff_cache", ".mypy_cache", ".pytest_cache", ".quality", ".venv",
             "node_modules", "build", "dist"}

KINDS = {
    "desktop": {
        "stack": "Python + PySide6 (Qt 6 Widgets), pytest-qt, PyInstaller",
        "commands": (
            "```bash\npython -m venv .venv && source .venv/bin/activate  "
            "# Windows: .venv\\Scripts\\activate\npip install -e \".[dev]\"\n"
            "python -m __PKG__              # run\npytest                          # test (headless)\n"
            "ruff check . && mypy            # lint + types\npython packaging/build.py       # build dist/\n```"
        ),
    },
    "web-static": {
        "stack": "static HTML + token CSS + vanilla JS modules, pytest + Playwright",
        "commands": (
            "```bash\npython -m http.server 8000      # preview at http://localhost:8000\n"
            "pip install -r requirements-dev.txt && python -m playwright install chromium\n"
            "pytest                          # structure, links, browser checks\n```"
        ),
    },
    "web-fastapi": {
        "stack": "FastAPI + Jinja2 + SQLite, progressive-enhancement JS, pytest",
        "commands": (
            "```bash\npython -m venv .venv && source .venv/bin/activate  "
            "# Windows: .venv\\Scripts\\activate\npip install -e \".[dev]\"\n"
            "python -m __PKG__              # http://127.0.0.1:8000\n"
            "pytest && ruff check . && mypy  # test, lint, types\n```"
        ),
    },
}


def names_for(title: str) -> dict[str, str]:
    words = re.findall(r"[A-Za-z0-9]+", title)
    if not words:
        sys.exit("NAME must contain letters or digits")
    slug = "-".join(w.lower() for w in words)
    pkg = "_".join(w.lower() for w in words)
    if pkg[0].isdigit():
        pkg = f"app_{pkg}"
    return {
        "__TITLE_SLUG__": "".join(w[:1].upper() + w[1:] for w in words),
        "__TITLE__": title.strip(),
        "__NAME__": slug,
        "__PKG__": pkg,
    }


def render(text: str, values: dict[str, str]) -> str:
    for key in sorted(values, key=len, reverse=True):
        text = text.replace(key, values[key])
    return text


def copy_tree(src: Path, dest: Path, values: dict[str, str]) -> list[Path]:
    written = []
    for path in sorted(src.rglob("*")):
        if path.is_dir() or SKIP_DIRS.intersection(path.relative_to(src).parts):
            continue
        rel = Path(render(str(path.relative_to(src)), values))
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            text = path.read_text(encoding="utf-8") if path.suffix in TEXT_SUFFIXES else None
        except UnicodeDecodeError:
            text = None
        if text is None:
            shutil.copy2(path, target)
        else:
            target.write_text(render(text, values), encoding="utf-8", newline="\n")
        written.append(rel)
    return written


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=sorted(KINDS))
    ap.add_argument("name", help='human-readable project name, e.g. "Task Pad"')
    ap.add_argument("--out", default=".", help="parent directory; the project folder is created inside")
    args = ap.parse_args()

    values = names_for(args.name)
    today = dt.date.today()
    kind = KINDS[args.kind]
    values |= {
        "__DATE__": today.isoformat(),
        "__YEAR__": str(today.year),
        "__PYVER__": "3.10",
        "__KIND__": args.kind,
        "__STACK__": kind["stack"],
    }
    values["__COMMANDS__"] = render(kind["commands"], values)

    dest = Path(args.out).resolve() / values["__NAME__"]
    if dest.exists() and any(dest.iterdir()):
        sys.exit(f"refusing to overwrite non-empty directory: {dest}")
    dest.mkdir(parents=True, exist_ok=True)

    written = copy_tree(SCAFFOLDS / "common", dest, values)
    written += copy_tree(SCAFFOLDS / args.kind, dest, values)
    if args.kind == "web-fastapi":
        css_dest = dest / "src" / values["__PKG__"] / "static" / "css"
        shutil.copy2(SCAFFOLDS / "web-static" / "css" / "base.css", css_dest / "base.css")
        written.append(css_dest.relative_to(dest) / "base.css")
    design = DESIGN_TEMPLATE.read_text(encoding="utf-8").replace("<Project name>", values["__TITLE__"])
    (dest / "DESIGN.md").write_text(design, encoding="utf-8", newline="\n")
    written.append(Path("DESIGN.md"))
    tokens = design_tokens.resolve_references(design_tokens.parse_frontmatter(design))
    renderers = {"css": design_tokens.to_css, "py": design_tokens.to_python}
    for kind_of_output, rel in TOKEN_OUTPUTS[args.kind].items():
        target = dest / render(rel, values)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(renderers[kind_of_output](tokens), encoding="utf-8", newline="\n")
        written.append(target.relative_to(dest))

    print(f"Created {args.kind} project '{values['__TITLE__']}' at {dest}")
    print(f"  package: {values['__PKG__']} | files: {len(written)}")
    print("\nNext:")
    print(render(kind["commands"], values).replace("```bash\n", "").replace("```", "").rstrip())
    print("\nThen: the designer edits DESIGN.md tokens; regenerate with scripts/design_tokens.py; "
          "verify with scripts/quality_gate.py.")
    return 0


if __name__ == "__main__":
    # Windows consoles/pipes default to cp1252, which cannot print emoji or arrows.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
