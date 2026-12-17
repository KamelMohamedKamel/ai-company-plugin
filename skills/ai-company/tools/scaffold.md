# Tool: scaffold.py

Creates a new project from a scaffold bundle in `assets/scaffolds/`. Shipped as Markdown; extract it with the snippet in `SKILL.md` § Tools, then run the extracted `scaffold.py`.

### `scaffold.py`
~~~~python
"""Create a production-shaped project skeleton from the company's templates.

Usage:
  python scaffold.py desktop     "Task Pad"      --out D:/projects
  python scaffold.py web-static  "Studio North"  --out .
  python scaffold.py web-fastapi "Acme Site"     --out .

Every project gets: tests, ruff/mypy config, GitHub Actions CI, README, CHANGELOG,
DESIGN.md (from the template), and the project memory files Agents.md, Status.md and
Decisions.md. Prints the next commands to run, then every TODO(scaffold) line the
caller must fill in (install steps, written for the project's package manager).

Templates are read from the skill's assets/scaffolds/<kind>.md bundles: one
"### `path`" heading and one ~~~~ fenced block per file.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib
import re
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

SKILL_DIR = Path(r"__SKILL_DIR__")  # filled in by the extractor in SKILL.md
SCAFFOLDS = SKILL_DIR / "assets" / "scaffolds"
DESIGN_TEMPLATE = SKILL_DIR / "assets" / "DESIGN.template.md"
FILE_BLOCK = re.compile(r"^### `([^`]+)`\n~~~~[^\n]*\n(.*?)^~~~~$", re.M | re.S)
TODO_MARK = "TODO(scaffold)"
PIP_DOCS = "https://pip.pypa.io/en/stable/cli/pip_install/"

KINDS = {
    "desktop": {
        "stack": "Python + PySide6 (Qt 6 Widgets), pytest-qt, PyInstaller",
        "commands": (
            "```bash\npython -m venv .venv && source .venv/bin/activate  "
            "# Windows: .venv\\Scripts\\activate\n"
            f"# {TODO_MARK}: install the project in editable mode with its dev extras ({PIP_DOCS})\n"
            "python -m __PKG__              # run\npytest                          # test (headless)\n"
            "ruff check . && mypy            # lint + types\npython packaging/build.py       # build dist/\n```"
        ),
    },
    "web-static": {
        "stack": "static HTML + token CSS + vanilla JS modules, pytest + Playwright",
        "commands": (
            "```bash\npython -m http.server 8000      # preview at http://localhost:8000\n"
            f"# {TODO_MARK}: install requirements-dev.txt ({PIP_DOCS}) and Playwright's Chromium "
            "(https://playwright.dev/python/docs/browsers)\n"
            "pytest                          # structure, links, browser checks\n```"
        ),
    },
    "web-fastapi": {
        "stack": "FastAPI + Jinja2 + SQLite, progressive-enhancement JS, pytest",
        "commands": (
            "```bash\npython -m venv .venv && source .venv/bin/activate  "
            "# Windows: .venv\\Scripts\\activate\n"
            f"# {TODO_MARK}: install the project in editable mode with its dev extras ({PIP_DOCS})\n"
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


def read_bundle(kind: str) -> dict[str, str]:
    bundle = SCAFFOLDS / f"{kind}.md"
    files = dict(FILE_BLOCK.findall(bundle.read_text(encoding="utf-8")))
    if not files:
        sys.exit(f"no files found in {bundle}")
    return files


def write_bundle(kind: str, dest: Path, values: dict[str, str]) -> list[Path]:
    written = []
    for rel_text, body in read_bundle(kind).items():
        rel = Path(render(rel_text, values))
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(body, values), encoding="utf-8", newline="\n")
        written.append(rel)
    return written


def todo_lines(dest: Path, written: list[Path]) -> list[str]:
    found = []
    for rel in written:
        for number, line in enumerate((dest / rel).read_text(encoding="utf-8").splitlines(), 1):
            if TODO_MARK in line:
                found.append(f"  {rel.as_posix()}:{number}: {line.strip()}")
    return found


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

    written = write_bundle("common", dest, values)
    written += write_bundle(args.kind, dest, values)
    if args.kind == "web-fastapi":
        css_rel = Path("src") / values["__PKG__"] / "static" / "css" / "base.css"
        (dest / css_rel).parent.mkdir(parents=True, exist_ok=True)
        (dest / css_rel).write_text(read_bundle("web-static")["css/base.css"], encoding="utf-8", newline="\n")
        written.append(css_rel)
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
    todos = todo_lines(dest, written)
    if todos:
        print(f"\n{TODO_MARK} lines to fill in (install steps for this project's package manager):")
        print("\n".join(todos))
    print("\nThen: the designer edits DESIGN.md tokens; regenerate with design_tokens.py; "
          "verify with quality_gate.py.")
    return 0


if __name__ == "__main__":
    # Windows consoles/pipes default to cp1252, which cannot print emoji or arrows.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
~~~~
