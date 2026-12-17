# Tool: design_tokens.py

Lints `DESIGN.md` and generates `tokens.css` / Qt `tokens.py`. Shipped as Markdown; extract it with the snippet in `SKILL.md` § Tools, then run the extracted `design_tokens.py`.

### `design_tokens.py`
~~~~python
"""Turn DESIGN.md token frontmatter into code, and lint it. Stdlib only.

Usage:
  python design_tokens.py DESIGN.md --lint                     contrast + required-token check
  python design_tokens.py DESIGN.md --css css/tokens.css       write CSS custom properties
  python design_tokens.py DESIGN.md --py src/pkg/ui/tokens.py  write Qt/Python token module
  python design_tokens.py DESIGN.md --css ... --py ... --check exit 1 if outputs are stale

DESIGN.md format: YAML frontmatter in the awesome-design-md / design.md style (colors,
colors-dark, typography, spacing, rounded, layout, motion, desktop, components). CSS names:
--color-*, --font-/--text-/--weight-/--leading-/--tracking-<style>, --space-*, --radius-*,
--layout-*, --motion-*. A dark block is emitted under prefers-color-scheme when colors-dark
exists.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MARKER = "Generated from DESIGN.md by design_tokens.py. Edit DESIGN.md, then regenerate."
REQUIRED_COLORS = ("bg", "surface", "ink", "muted", "accent", "accent-hover", "on-accent", "border")
CONTRAST_PAIRS = (
    ("ink", "bg", 4.5, "body text"),
    ("ink", "surface", 4.5, "text on cards/inputs"),
    ("muted", "bg", 4.5, "secondary text"),
    ("on-accent", "accent", 4.5, "primary button label"),
    ("on-accent", "accent-hover", 4.5, "primary button label (hover)"),
    ("accent", "bg", 3.0, "accent as UI component/focus ring"),
    ("danger", "bg", 4.5, "error text"),
)
TYPO_PROPS = {"fontFamily": "font", "fontSize": "text", "fontWeight": "weight",
              "lineHeight": "leading", "letterSpacing": "tracking"}


def _scalar(raw: str) -> str:
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
        return raw[1:-1]
    return re.split(r"\s+#", raw, maxsplit=1)[0].strip()


def parse_frontmatter(text: str) -> dict:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("DESIGN.md has no YAML frontmatter (first line must be ---)")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        raise ValueError("frontmatter is not closed with ---") from None
    root: dict = {}
    stack: list[tuple[int, dict]] = [(-1, root)]
    i = 1
    while i < end:
        line = lines[i]
        i += 1
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", "- ")):
            continue
        indent = len(line) - len(line.lstrip(" "))
        key, sep, rest = stripped.partition(":")
        if not sep:
            continue
        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        key = _scalar(key)
        value = rest.strip()
        if value in (">", "|", ">-", "|-"):
            block = []
            while i < end and (not lines[i].strip() or
                               len(lines[i]) - len(lines[i].lstrip(" ")) > indent):
                block.append(lines[i].strip())
                i += 1
            parent[key] = " ".join(b for b in block if b)
        elif value:
            parent[key] = _scalar(value)
        else:
            child: dict = {}
            parent[key] = child
            stack.append((indent, child))
    return root


def resolve_references(tokens: dict) -> dict:
    """Resolve "{group.key}" colour references (e.g. accent: "{colors.primary}")."""
    for scheme in ("colors", "colors-dark"):
        colors = tokens.get(scheme)
        if not isinstance(colors, dict):
            continue
        for key in list(colors):
            value = str(colors[key])
            for _ in range(5):
                m = re.fullmatch(r"\{([a-z-]+)\.([\w-]+)\}", value.strip())
                if not m:
                    break
                group = tokens.get(m.group(1), {})
                if m.group(2) not in group:
                    raise ValueError(f"{scheme}.{key} references unknown {{{m.group(1)}.{m.group(2)}}}")
                value = str(group[m.group(2)])
            colors[key] = value
    return tokens


def _hex_to_rgb(value: str) -> tuple[float, float, float]:
    h = value.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ValueError(f"not a #RRGGBB colour: {value}")
    r, g, b = (int(h[k:k + 2], 16) / 255 for k in (0, 2, 4))
    return r, g, b


def _luminance(value: str) -> float:
    def channel(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in _hex_to_rgb(value))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    la, lb = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def lint(tokens: dict) -> list[str]:
    problems = []
    for scheme in ("colors", "colors-dark"):
        colors = tokens.get(scheme)
        if colors is None:
            if scheme == "colors":
                problems.append("missing `colors` section")
            continue
        missing = [c for c in REQUIRED_COLORS if c not in colors]
        if missing:
            problems.append(f"{scheme}: missing {', '.join(missing)}. For a brand file, add the "
                            f'role names as references, e.g. accent: "{{colors.primary}}"')
        for fg, bg, minimum, use in CONTRAST_PAIRS:
            if fg in colors and bg in colors:
                try:
                    ratio = contrast(colors[fg], colors[bg])
                except ValueError as exc:
                    problems.append(f"{scheme}: {exc}")
                    continue
                if ratio < minimum:
                    problems.append(f"{scheme}: {fg} on {bg} = {ratio:.2f}:1 < {minimum}:1 ({use})")
    if "colors-dark" in tokens:
        extra = set(tokens["colors"]) ^ set(tokens["colors-dark"])
        if extra:
            problems.append(f"colors and colors-dark keys differ: {', '.join(sorted(extra))}")
    return problems


def _css_value(value: str, tokens: dict) -> str:
    def ref(m: re.Match[str]) -> str:
        group, _, name = m.group(1).partition(".")
        prefix = {"colors": "color", "rounded": "radius", "spacing": "space"}.get(group, group)
        return f"var(--{prefix}-{name})"
    return re.sub(r"\{([a-z-]+\.[\w-]+)\}", ref, str(value))


def to_css(tokens: dict) -> str:
    out = [f"/* {MARKER} */", ":root {"]
    for k, v in tokens.get("colors", {}).items():
        out.append(f"  --color-{k}: {v};")
    for style, props in tokens.get("typography", {}).items():
        if isinstance(props, dict):
            for prop, prefix in TYPO_PROPS.items():
                if prop in props:
                    out.append(f"  --{prefix}-{style}: {props[prop]};")
    for group, prefix in (("spacing", "space"), ("rounded", "radius"), ("layout", "layout"),
                          ("motion", "motion")):
        for k, v in tokens.get(group, {}).items():
            out.append(f"  --{prefix}-{k}: {_css_value(v, tokens)};")
    out.append("}")
    if "colors-dark" in tokens:
        out.append("@media (prefers-color-scheme: dark) {\n  :root {")
        out += [f"    --color-{k}: {v};" for k, v in tokens["colors-dark"].items()]
        out.append("  }\n}")
    return "\n".join(out) + "\n"


def _px(value: str, default: int) -> int:
    m = re.fullmatch(r"\s*([\d.]+)\s*(px|rem)?\s*", str(value))
    if not m:
        return default
    number = float(m.group(1))
    return round(number * 16 if m.group(2) == "rem" else number)


def to_python(tokens: dict) -> str:
    def palette(name: str) -> str:
        items = tokens.get(name) or tokens.get("colors", {})
        body = "".join(f'    "{k.replace("-", "_")}": "{v}",\n' for k, v in items.items())
        return "{\n" + body + "}"
    desktop = tokens.get("desktop", {})
    body_font = tokens.get("typography", {}).get("body", {}).get("fontFamily", "sans-serif")
    font = desktop.get("fontFamily", body_font).replace('"', "'")
    return (
        f'"""{MARKER}"""\n\n'
        f"LIGHT: dict[str, str] = {palette('colors')}\n\n"
        f"DARK: dict[str, str] = {palette('colors-dark')}\n\n"
        f'FONT_STACK = "{font}"\n'
        f"FONT_SIZE_PX = {_px(desktop.get('fontSize', '14px'), 14)}\n"
        f"RADIUS = {_px(desktop.get('radius', '8px'), 8)}\n"
        f"SPACE = {_px(desktop.get('space', '8px'), 8)}\n"
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("design", help="path to DESIGN.md")
    ap.add_argument("--css", help="write CSS custom properties here")
    ap.add_argument("--py", help="write the Python/Qt token module here")
    ap.add_argument("--lint", action="store_true", help="check required tokens and contrast")
    ap.add_argument("--check", action="store_true", help="fail if --css/--py outputs are stale")
    args = ap.parse_args()

    try:
        tokens = resolve_references(parse_frontmatter(Path(args.design).read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        print(f"design_tokens: {exc}")
        return 2

    status = 0
    if args.lint:
        problems = lint(tokens)
        for p in problems:
            print(f"LINT FAIL  {p}")
        if not problems:
            schemes = "light + dark" if "colors-dark" in tokens else "light"
            print(f"LINT PASS  required colours present; contrast OK ({schemes})")
        status |= 1 if problems else 0

    for path, render in ((args.css, to_css), (args.py, to_python)):
        if not path:
            continue
        content = render(tokens)
        target = Path(path)
        if args.check:
            current = target.read_text(encoding="utf-8") if target.exists() else ""
            if current != content:
                print(f"STALE      {target} (run design_tokens.py without --check to regenerate)")
                status |= 1
            else:
                print(f"UP TO DATE {target}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8", newline="\n")
            print(f"WROTE      {target}")
    return status


if __name__ == "__main__":
    # Windows consoles/pipes default to cp1252, which cannot print emoji or arrows.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
~~~~
