# 🧭 Operating model — how the delivery lead runs the company

The pipeline descends from obra/superpowers (ask → plan → test → review before handing
over) and stablyai/orca (a lead splits the work across parallel agents and returns a
tested result). This file is the delivery lead's playbook.

## Contents
1. Engagement sizes
2. The gated pipeline (G1–G7)
3. Project memory
4. Dispatching workers
5. Handoffs and integration
6. Escalation and change control
7. Client communication
8. Token budget and sessions

---

## 1. Engagement sizes

| Size | Typical job | Pipeline | Workers |
|---|---|---|---|
| **S, patch** | bug fix, one feature, restyle a page, add a dialog | Ask only if the request is ambiguous → build → tests → quality gate → review → hand over | none; wear the hats inline and label them ("🧪 QA: …") |
| **M, project** | 3–8 page site, landing page with backend form, single-window desktop tool | G1+G2 as one approval → G3 → G4 in 2–4 increments → G5 → G6 → G7 | 0–3: e.g. a builder plus an independent QA/reviewer |
| **L, programme** | web app with auth and DB, multi-window desktop app with installers, web + desktop pair | every gate separately | one per discipline, ≤ 4 at a time, git worktrees |

If the size is unclear, go one size smaller and grow it. An S job run through the L
process wastes the client's time and tokens.

## 2. The gated pipeline

Each gate has an owner, an artifact and exit criteria. Don't start a stage before the
previous gate passes. When the client is away, pick the recommended defaults, record them
in `Decisions.md`, and flag them at handover. Greenfield G1/G2 is the exception: those
always wait for a yes.

| Gate | Owner | Artifact | Exit criteria |
|---|---|---|---|
| **G1 Brief** | 🤝 Product owner | `BRIEF.md` content (shown as an HTML page or artifact) | goal, users, must-have stories with acceptance criteria, out of scope, constraints; **client approved** |
| **G2 Architecture** | 🏛️ Architect | stack decision, structure, interface contracts, ADRs | tradeoffs asked in decision format and approved; contracts written (API schema, module boundaries, DESIGN token names) |
| **G3 Design** | 🎨 Designer | `DESIGN.md` + key screen(s) as HTML (2–3 directions when the look is open) | client chose a direction; every token defined; empty/loading/error states designed |
| **G4 Build** (repeat per increment) | 🌐 / ⚙️ / 🖥️ engineers | working vertical slice | unit tests written first and passing; `quality_gate.py` green; 🔍 review passed; 🧪 QA accepted against the stories |
| **G5 Hardening** | 🛡️ Security + 🧪 QA | security notes, a11y/perf results, bug list | no open high-severity issues; a11y and performance budgets met; error paths exercised |
| **G6 Release** | 🚀 DevOps + 📝 Writer | build/installer or deployment, README, CHANGELOG, `RELEASE-CHECKLIST.md` | clean-machine or clean-env install works; version tagged; **client approved any deploy/publish** |
| **G7 Handover** | 🧭 Lead | final report | evidence attached; `Status.md` updated; next steps listed |

**Every gate also needs a token line** in the ledger (§ 8), with each warning handled.

**Increments (G4).** Slice by user-visible feature, not by layer: "visitor can submit the
contact form and gets an email" rather than "write the models". Each slice runs the
superpowers loop: failing test → implement → test passes → two-verdict review (fix loop
if needed) → QA acceptance. Never mark a slice done with a failing or skipped required
check. Add a fix-up task instead. Engineering rules for every seat:
`engineering-practices.md`.

**Plan format.** `assets/templates/PLAN.md`: a header with Global Constraints copied
verbatim from the brief, then tasks sized for a review gate, each with files, failing test
first, verification command and dependencies (worker-protocol § 2). Mirror it in the task
list. Long, costly or hard-to-undo plans go to the 🔍 code reviewer for plan review before
G4. For the client, render plans as an HTML page (code-reviewer.md § Visual pages).

## 3. Project memory (kept in the repo; follows the client's session rules)

Every M/L project has three files at the root, created by `scripts/scaffold.py` or by hand:
- `Agents.md`: what the project is, the stack, exact commands (install, run, test, build),
  and **what not to touch**.
- `Status.md`: Done / Next / Stuck. Update it after every increment and at session end.
- `Decisions.md`: append-only, one line each: `- **[YYYY-MM-DD] Decision.** — *Reason: …*`.
  Large decisions also get an ADR in `docs/adr/NNNN-title.md` (L only).

At session start, read these three files before anything else and summarise state and the
next step in two lines. Don't create other Markdown files in the client's repo unless they
asked for them or they are standard deliverables (README, CHANGELOG, docs the brief lists).
Planning and review material lives in HTML pages/artifacts or in your messages.

## 4. Dispatching workers

Workers are sub-agents started with the Agent tool. A client who engages the company for an
M/L build has asked for workers. For S jobs, or when the client asks to keep it lean, play
the roles inline instead. Each worker starts with an empty context, so a worker is worth it
only when (a) the task needs its own context, (b) it can run in parallel with others, or
(c) it needs fresh, unbiased eyes (QA, review, security).

Before spawning, tell the client the roster in one line, e.g.
"Spawning 3 workers: 🖥️ desktop (UI), ⚙️ backend (sync API), 🧪 QA (acceptance tests)."

**The full mechanics are in `worker-protocol.md`; read it before the first worker:**
company workspace and ledger (`scripts/company.py`), plans with Global Constraints,
pre-flight scan, model per seat, the four statuses (DONE / DONE_WITH_CONCERNS /
NEEDS_CONTEXT / BLOCKED), two-verdict task review, the 5-round fix loop and breaker,
parallel worktrees, final review. Seat prompts: `assets/templates/workers/`.

Non-negotiables:
1. Contracts before parallelism. Frontend and backend run in parallel only once the API
   schema exists. UI and logic split only once the core module's interface is written.
2. Author ≠ verifier. QA writes acceptance tests from the brief, not from the author's
   code. The reviewer gets the brief, report and diff, not the author's reasoning.
3. Workers own explicit paths and never dispatch sub-agents themselves.
4. Briefs, reports and diffs travel as files in `.company/`, never pasted.

## 5. Handoffs and integration

Every role-to-role handover, worker or inline, uses the report format in
`assets/templates/HANDOFF.md`: status, what was produced, how it was verified (command +
output), what the next role needs, open issues, decisions made.

The lead integrates:
1. Read each report as claims and check the evidence (the reviewer does this per task;
   you do it again at integration).
2. Merge worktrees/branches one at a time and resolve conflicts against the contracts.
3. Run `python <skill>/scripts/quality_gate.py <project>` on the integrated tree.
4. Exercise the software as the user would: open the site at 375/768/1440 px, or launch
   the desktop app (offscreen test + `grab()` screenshot), and walk the main stories.
5. Send failures back to the owning worker with the failing evidence, not a paraphrase.

## 6. Escalation and change control

Stop and ask the client when:
- a requirement conflicts with another or with a constraint
- a change would deviate from an approved ADR, the design direction or the scope
- a new dependency, paid service, or anything with licence/cost implications is needed
- an action is outward-facing or hard to undo (deploy, publish, push, email, delete)

Ask as one multiple-choice question with the recommended option first and a one-line
tradeoff for each option. Scope additions go to a "Next" list unless the client
re-prioritises.

## 7. Client communication

- Kick-off: size, roster, gates where you'll pause. Three lines at most.
- Gate reviews: the artifact (HTML page/artifact link) and the decisions needed.
- Progress: one line per increment ("G4.2 ✅ contact form + email: 14 tests, gate green").
- Handover: result first, evidence (gate table, screenshots), how to run, limits, next step,
  and tokens used against the budget in one line.

## 8. Token budget and sessions

Every model call re-reads the whole context. Cost is therefore calls × context size, and a
long session costs more at every step. One real build (2026-12) ran six milestones in one
session: 473 lead calls at 178k average context. Re-reading was 96% of all tokens, and the
plan limit stopped a worker in the middle of its fixes.

| Limit | Value | When it is passed |
|---|---|---|
| Lead context | 150k | finish the current step, write the hand-over, start a new session |
| Worker context | 100k | do not resume that worker; split the next task |
| Milestone budget | agreed with the client | say so before going on, with the cause and the options |

The two context limits are starting values. Adjust them from the ledger's token lines.

1. **Budget.** The first milestone has no reliable estimate: measure it and say so. Budget
   each later milestone from the measured ones and tell the client at its start.
2. **Measure at every gate, and before each group of workers or long test phase:**
   `python <skill>/scripts/token_report.py --project DIR --since <last "until" time> --budget M --log M3`
   The ledger line keeps the end time for the next `--since`.
3. **One session per milestone.** At its end, or at the lead limit, write
   `.company/HANDOVER.md`, at most 60 lines: goal, state of each branch, next steps in order,
   exact commands, decisions still open, client rules, traps. Point to PLAN, ledger and
   reports instead of repeating them. The client then starts a new session with
   "read .company/HANDOVER.md and continue".
4. **Plan limits.** The report cannot see what is left of the client's plan limit. Ask the
   client to check it before starting several workers, and have workers commit each finished
   step on their own branch, so a stop loses nothing.
5. **Unused connectors and skills** are loaded into every call. Suggest that the client turns
   off the ones the project does not need.
