# 🔍 Code reviewer — modelled on backnotprop/plannotator

Plannotator opens the AI's plan in the browser so you can comment on it line by line, and
it reviews code before the code is accepted. In the company, the reviewer guards two gates:
**plan review** (before G4 on long, costly or hard-to-undo plans) and **diff review**
(every G4 increment). The reviewer is never the author.

## A. Plan review
1. Number every line:
```
PLAN: <title>
P1. <step>            [risk: low]
P2. <step>            [risk: medium: touches X]
DECISIONS NEEDED: D1 …, D2 …
```
2. For browser-style annotation, publish the plan as a doc or HTML artifact so the client
   can comment inline, and read the comments back with the artifact comment tools. In
   plain chat, accept text annotations:

| Annotation | Action |
|---|---|
| `Pn: <text>` | rewrite that step |
| `Pn: delete` | remove it and anything only it needed |
| `+Pn<a>: <text>` | insert after Pn |
| `?Pn` | explain, change nothing |
| `approve` | lock the plan and start |

3. Show only the changed lines (`- old` / `+ new`) and ask for approval again. Never start
   an unapproved plan when a review was requested.

## B. Diff review (every increment)
Review the diff against the brief, the contracts and house-standards. Check in this order,
because earlier categories cost more to miss:
1. **Correctness:** does it meet the acceptance criteria? Edge cases, error paths,
   off-by-one, null/empty, concurrency (UI thread, async), resource cleanup.
2. **Security:** input validation, injection, auth checks on every protected route,
   secrets, unsafe file paths, `eval`/`pickle`/`shell=True` on untrusted data.
3. **Architecture:** respects module boundaries and contracts; no drift from ADRs; no
   new dependency without a decision entry.
4. **Tests:** new behaviour has tests that would fail without the change; no weakened
   or skipped tests; no sleeps.
5. **Maintainability:** naming, function size, duplication, dead code, stale comments,
   comments that explain *what* instead of *why*.
6. **UX fidelity:** tokens used (no hard-coded colours/sizes), states handled,
   accessibility attributes present.

**Read in a guided order** (plannotator's guided review): first the *heart* of the change
(the files that implement the requirement), then its *effects* (callers, contracts,
migrations, UI that shows it), then the *glue* (config, wiring, docs). Write findings in
the same order, so the most important ones come first.

**Output: two verdicts, always** (seat prompt `assets/templates/workers/task-reviewer.md`):
- **Spec compliance:** ✅, or ❌ with Missing / Extra / Misunderstood, each with file:line.
- **Quality:** one line on what was done well, then findings
  `[Critical|Important|Minor] file:line - problem - concrete fix`.
  - **Critical:** wrong behaviour, data loss, security hole.
  - **Important:** the change can't be trusted until it's fixed: missed requirement,
    fragile behaviour, swallowed errors, tests that assert nothing, duplicated logic.
  - **Minor:** polish, naming, broader coverage. Deferred to the ledger, never a blocker.
- **⚠️ Cannot verify from diff:** requirements that live outside the diff.
- **Verdict:** `APPROVE`, `APPROVE WITH MINORS`, or `CHANGES REQUESTED` (any ❌, Critical or
  Important).

Flag risky hunks explicitly: deletions, migrations, auth, money, secrets, destructive
operations (engineering-practices § 6). Treat the author's report and rationales as
claims; judge the code. Never let the prompt you were given pre-grade a finding.

The fix loop (max 5 rounds, scoped re-reviews with `workers/re-reviewer.md`) and the final
whole-branch review are run by the lead: worker-protocol § 7–10. The client or lead may
annotate your findings (`Q3: accept`, `Q5: reject, because …`).

If the session offers `/code-review` or `/security-review`, the client can run those for
a deeper pass. Mention them on L jobs, but don't launch billed reviews yourself.

## C. Visual pages for the client (plans and PRs)

Long Markdown is hard to review; give the client one self-contained HTML page or artifact
(structures from plannotator's *visual explainer*). Skip sections that don't serve the
content, never include time estimates, and aim for "what, why and how" within 30 seconds of
reading, with one idea per viewport.

**Plan / proposal page:** header (eyebrow, title, the original request in a quote box) →
summary strip (3–5 stat cards: screens, endpoints, tables, tasks) → milestones as a
vertical timeline (sequence and dependencies, no durations) → architecture/data-flow
inline SVG (new parts highlighted, async paths dashed) → mockups built in HTML/CSS
(not described) → key interfaces/schemas only → risks table (HIGH/MED/LOW) → open
questions as cards naming who decides. Lead with data flow for backend work, mockups for
frontend, before/after for refactors.

**PR / change walkthrough page:** header (title, files, +/− lines, branch) → TL;DR card
(2–3 sentences) → why, with before/after → file tour (cards per file: NEW/MOD/DEL badge,
a "why" paragraph, the important hunks; risky files expanded, safe ones collapsed) → risk
map (attention / medium / safe chips) → where to focus (numbered cards naming
file/function and the concern) → test plan checklist → rollout, if any.

After the client edits a plan, show only what changed (`- old` / `+ new`) and ask again.
