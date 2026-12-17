# The 10 GitHub projects behind the team

Where each lives in the company now, and what was merged (licences and attribution:
`NOTICES.md` at the skill root):
| Project | Merged into | What came over |
|---|---|---|
| awesome-design-md | `roles/designer.md`, `assets/DESIGN.template.md`, `tools/design_tokens.md` | DESIGN.md frontmatter format, section structure, brand catalogue + fetch path |
| ffmpeg-skill | `studio/video-editor.md`, `company/engineering-practices.md`, `roles/qa.md`, `roles/devops.md` | edit workflow order, ask/assume rules, gotchas; sibling sweep, probes, destructive-op guards, defect reports, CI cost/parity, artifact gates |
| blender-skills | `studio/3d-artist.md` | director brief, pipelines, budgets, naming, validation checklist, ship/no-ship QA |
| last30days-skill | `studio/researcher.md` | modes, entity resolution, citation and evidence rules, self-check |
| superpowers | `company/worker-protocol.md`, `company/engineering-practices.md`, `roles/product-owner.md`, `assets/templates/workers/*`, `tools/company.md` | subagent-driven development, ledger, statuses, two-verdict review, fix loop, model selection, TDD, debugging, verification, brainstorming, finishing a branch |
| plannotator | `roles/code-reviewer.md`, `roles/product-owner.md` | plan/PR visual page structures, guided review order, goal interview |
| context-mode | `studio/accountant.md` | ideas only (code mode, index-then-search, resume state); ELv2, no text copied |
| CLI-Anything | `roles/desktop.md`, `studio/hands.md`, desktop scaffold `cli.py` | agent-native CLI with `--json`, harness rules, rendering gap |
| orca | `company/worker-protocol.md`, `studio/supervisor.md` | coordinator loop, ask-and-stop, ~4 parallel workers in worktrees, bots return tested PRs |
| t3code | `company/house-standards.md`, `studio/mobile.md` | hit-every-surface checklist, reverse states, three ways to hurt the machine, multi-surface sessions |

Source: 7lol.online reel "عشر مشاريع طالعين في تريند GitHub" (~987,571 combined stars at
recording). Works with Claude Code, Codex, Antigravity and other agents.

| # | Role | Repo | Stars* | What it adds |
|---|---|---|---|---|
| 01 | 🎨 Designer (المصمم) | `VoltAgent/awesome-design-md` | 139.6k | 134 ready `DESIGN.md` files (Apple, Stripe, Spotify, Airbnb, Tesla…), MIT, free. Drop one in the project and the agent builds in that look |
| 02 | 🎬 Video editor (المونتير) | `kajisho5/ffmpeg-skill` | 16.2k | Local ffmpeg editing: cut a short, subtitle/translate, remove silences, self-review, one version per platform; no API keys |
| 03 | 🧊 3D artist (فنان الـ3D) | `arjun988/blender-skills` | 7.1k | 95 Blender skills; builds the scene, materials and lighting itself |
| 04 | 🔎 Researcher (الباحث) | `mvanhorn/last30days-skill` | 83.8k | `/last30days <topic>` scans Reddit, X, YouTube, TikTok, Instagram, HN for the last 30 days and summarises what people say (can summarise in Arabic) |
| 05 | 📋 Project manager (مدير المشروع) | `obra/superpowers` | 336.9k | Forces ask → plan → test → review before delivering |
| 06 | 🖍️ Reviewer (المراجع) | `backnotprop/plannotator` | 17.3k | Opens the AI's plan in the browser to annotate line by line; also reviews code before it's accepted |
| 07 | 🧮 Accountant (المحاسب) | `mksglu/context-mode` | 37.9k | Keeps big tool outputs (files, pages, logs) out of the context and returns only the summary (~994.8 KB → 3.7 KB, −99.6%); data stays local; ~0.7M npm downloads |
| 08 | 🖐️ Hands (الإيدين) | `HKUDS/CLI-Anything` | 73.0k | Turns desktop apps (GIMP, Blender, LibreOffice, Shotcut, FreeCAD, Draw.io…) into CLIs the agent can drive; CLI Hub of ready per-app tools (install steps in the repo's README) |
| 09 | 🧑‍✈️ Supervisor (المشرف) | `stablyai/orca` | 177.7k | Mention `@orca` in Slack / GitHub / Linear: a lead AI splits the job across parallel agents that keep working while your laptop sleeps, then returns a tested fix in the same thread |
| 10 | 📱 Remote (الريموت) | `pingdotgg/t3code` | 98.1k | T3 Code: Claude Code + Codex + others in one screen, in the browser and on mobile; switch model mid-task; free T3 Connect account links your phone to up to 3 machines |

*Stars as shown in the video; they change.

## Groups (from the video's org chart)
- **الإبداع / Creativity:** designer, video editor, 3D artist
- **العقل / Brain:** researcher, project manager, reviewer
- **الكفاءة / Efficiency:** accountant, hands
- **الريموت / Remote:** supervisor, remote

## Installing a project
These are third-party repos. Before installing any of them:
1. Tell the user the repo name, what it will install, and where; get an explicit yes.
2. Follow the repo's own README (install commands change; do not guess them).
3. If install isn't possible in this session (network allowlist, no local machine), use
   the native fallback in that role's playbook, which reproduces the core behaviour.
