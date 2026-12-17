# Kamel AI Company: multi-agent dev team plugin for Claude Code

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Build, test, review and ship **websites, landing pages, web apps (FastAPI) and Python desktop GUI apps (PySide6/Qt, Tkinter, installers)** with a team of specialised Claude Code subagents.

Packages the `ai-company` skill as a Claude Code plugin. Claude acts as the delivery lead of
a small software company and dispatches specialised workers (product owner, architect,
designer, frontend, backend, Python desktop, QA, security, DevOps, tech writer, code
reviewer) plus a studio (design systems, video, 3D, research, automation, cost control,
supervision).

## Layout

```
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   local marketplace, so the folder can be installed directly
skills/ai-company/                the skill: SKILL.md, references/, assets/, tools/, licenses/
```

## Install

From inside Claude Code:

```
/plugin marketplace add KamelMohamedKamel/ai-company-plugin
/plugin install kamel-ai-company@kamel-ai-company-marketplace
```

From a local clone: `/plugin marketplace add "<path to the clone>"`, then the same install command.

Or load it for one session without installing:

```
claude --plugin-dir "<path to this folder>"
```

The skill is then available as `kamel-ai-company:ai-company`. It triggers on its own for matching
requests (build a website, desktop app, "use the team", …).

## Requirements

The helper tools in `skills/ai-company/tools/` ship as Markdown (one fenced Python block each), so the
plugin contains no executable files. Claude extracts them to `~/.cache/kamel-ai-company/tools`
before first use (see `SKILL.md` § Tools). They need Python 3.10+. `quality_gate.py`
uses ruff/pytest when present; the video and 3D studio roles expect ffmpeg / Blender on PATH.

## Licence

MIT, see [LICENSE](LICENSE). Copyright (c) 2026 Kamel Mohamed Kamel.


Third-party attribution is in `skills/ai-company/NOTICES.md`; licence texts are in
`skills/ai-company/licenses/`.
