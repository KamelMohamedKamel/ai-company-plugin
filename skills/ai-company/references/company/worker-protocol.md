# Worker protocol: how the lead runs agent workers

Adapted from obra/superpowers (subagent-driven development, dispatching parallel agents,
fix loop, final review; MIT) and stablyai/orca (coordinator loop, ask/answer, parallel
worktrees; MIT). See `NOTICES.md`. Read this before the first worker of a job.

## Contents
1. The company workspace and ledger
2. Plans the workers can execute
3. Pre-flight scan
4. Choosing a model per seat
5. Dispatching an implementer
6. Handling the four statuses
7. Task review (two verdicts)
8. The fix loop and the breaker
9. Parallel work
10. Final review and finish
11. Rationalisations to refuse

---

## 1. The company workspace and ledger

Run `python <skill>/scripts/company.py init <project>` once per job. It creates
`<project>/.company/` (git-ignored) holding:
- `ledger.md`: the recovery map. Conversation memory does not survive context compaction;
  the ledger and `git log` do. Lead controllers without a ledger have re-dispatched whole
  sequences of finished tasks, the single most expensive failure seen in practice.
- `briefs/`, `reports/`, `reviews/`: every artifact passed between seats is a **file**.
  What you paste into a prompt, and what a worker prints back, stays in your context for
  the rest of the session. Pass paths, not contents.

Ledger lines (append, never rewrite):
```
# Company ledger: <project>, plan: <plan path>
Preflight: <table row or "clean">
Ruling: <conflict> -> <decision and why>
Task 3: dispatched (base a1b2c3d, implementer agent <id>, model sonnet)
Task 3: fix round 2/5 (1 addressed, 1 open: <one-liner>; commits a1b2c3d..e4f5a6b)
Task 3: minor (deferred): <one-liner>
Task 3: parked: <finding> Ruling: <why the code stands>
Task 3: complete (commits a1b2c3d..e4f5a6b, review clean)
Tokens M3 (2026-01-31): <written by token_report.py --log>
```
After any interruption or compaction: `python company.py status <project>` prints the
ledger tail, and you resume from the first task not marked complete. Trust the ledger and
git over your recollection.

## 2. Plans the workers can execute

Use `assets/templates/PLAN.md`. Two parts matter most:
- **Global Constraints:** the project-wide requirements (versions, dependency limits,
  naming, copy rules, platform targets, DESIGN.md tokens, performance budgets), one per
  line, values copied **verbatim** from the brief. Every task implicitly includes them.
- **Tasks sized for a gate:** a task is the smallest unit that carries its own test cycle
  and is worth a fresh reviewer's verdict. Fold setup, configuration and docs into the
  task whose deliverable needs them. Split only where a reviewer could reject one task
  while approving its neighbour. Each task names its files, its tests (with the expected
  failure first), the verification command, and its dependencies (the task graph).

## 3. Pre-flight scan (before Task 1)

Scan the plan once and write the result as a table in the ledger:
- one row per pair of tasks that share a file or interface: what one produces against
  what the other consumes, and what you found
- one row per task: does its own text agree with itself (tests it specifies vs code it
  specifies, files it creates vs files it later touches)?
- anything the plan mandates that the review rubric treats as a defect

Rule on every conflict now, with the brief as the authority and the plan as its argument.
Log each ruling. "Scan clean" without the rows is not a scan.

## 4. Choosing a model per seat

The Agent tool takes `model` (`haiku`, `sonnet`, `opus`, …). Set it explicitly. An
omitted model inherits the session's, which is often the most expensive. Never name a
model costlier than the session's own unless the client asks.

| Seat | Model |
|---|---|
| Implementer, plan contains the complete code (transcription + tests), single-file mechanical fix | cheapest (`haiku`) |
| Implementer working from prose, multi-file integration, debugging; every reviewer; QA | mid (`sonnet`) as the floor |
| Architecture alternatives, final whole-branch review, fix-loop rounds 4–5 | most capable allowed (the session's model) |

Turn count beats token price: the cheapest models often take 2–3× the turns on multi-step
work and cost more overall. That is why mid tier is the floor for judgement seats.

## 5. Dispatching an implementer

1. Record `BASE = git rev-parse HEAD`.
2. Write the brief to `.company/briefs/task-N.md` (template
   `assets/templates/workers/implementer.md`): plan header with Global Constraints, the task's
   full text, and the role playbook path. The brief is the only home of exact values.
3. The dispatch prompt itself carries: one line on where the task fits; the brief path
   ("read this first: it is your requirements"); interfaces/decisions from earlier
   tasks the brief cannot know; your resolution of any ambiguity; the report path
   `.company/reports/task-N.md`. It never carries the history of earlier tasks.
4. Workers never dispatch sub-agents, neither helpers nor reviewers. Review is scheduled
   by the lead. A worker-spawned reviewer duplicates a seat at full cost and its approval
   counts for nothing.
5. Record the implementer's agent ID in the ledger (fix rounds 1–3 resume it with
   SendMessage).
6. One implementer per working tree at a time. Parallel implementers need separate
   worktrees (§ 9).

## 6. Handling the four statuses

Implementers end with a short contract (≤ 15 lines; the detail is in the report file):
**Status** · commits · one-line test summary · concerns · report path.

| Status | Lead action |
|---|---|
| `DONE` | build the review package (§ 7) and dispatch the task reviewer |
| `DONE_WITH_CONCERNS` | read the concerns: correctness/scope concerns get resolved before review; observations get noted and review proceeds |
| `NEEDS_CONTEXT` | answer the question (from the brief, the codebase, or the client if it is the client's call), then resume the same worker |
| `BLOCKED` | change something: more context (same model), a more capable model, a smaller task, or a ruling that corrects the plan. Never re-send the same prompt to the same model. |

A worker that needs a decision asks and stops (status `NEEDS_CONTEXT`), it does not
guess. If the answer is the client's to give, keep the worker waiting and ask the client.

## 7. Task review (two verdicts)

1. Build the package: `python company.py review-package <project> BASE HEAD --name task-N`
   writes commit list, stat and full diff with context to `.company/reviews/task-N.diff`
   and prints the path. Use the recorded BASE, never `HEAD~1` (that drops all but the last
   commit of a multi-commit task).
2. Dispatch the reviewer (`assets/templates/workers/task-reviewer.md`) with three paths
   (brief, report, package) plus the Global Constraints block copied verbatim.
3. The reviewer returns **Spec compliance** (✅ or ❌ with missing / extra / misunderstood)
   **and Quality** (findings with `file:line`, severity Critical / Important / Minor). A
   report missing either verdict is not a review.
4. Do not pre-judge. A prompt that says "do not flag X", "at most Minor" or "the plan chose"
   is sparing you a review loop at the client's expense. Let the reviewer raise it, and
   adjudicate later.
5. Reviewers treat the implementer's report as claims, read the diff once, don't re-run
   suites the report already evidences, and check outside the diff only for a named risk.
6. Items marked "⚠️ cannot verify from diff" are your job: check them yourself, or carry
   them to the final review.

## 8. The fix loop and the breaker

Triggered by spec ❌, any Critical/Important finding, or a ⚠️ you confirmed. Minor findings
never enter the loop: ledger them as `minor (deferred)` for the final review to triage.

A round = one fix dispatch + one **scoped** re-review (`workers/re-reviewer.md`, package
from the previous reviewed head to the new head). The re-reviewer marks each finding
ADDRESSED / NOT ADDRESSED and flags new breakage in the fix diff only. Max **5 rounds**:
- Rounds 1–3: resume the original implementer with the open findings verbatim, if
  `token_report.py` shows its peak context under 100k and it stopped less than an hour ago.
  Otherwise dispatch a fresh one on the same model with three paths only: the findings, the
  diff package and the report. Resuming re-reads the worker's whole history on every call.
- Rounds 4–5: a fresh implementer on a more capable model: "A prior implementer tried
  this N times; you own it now. Read the report file for what was tried."
- Every round the implementer appends to the same report: what changed, the covering
  tests, the command, the output. No re-review until all three are there.
- Never fix findings yourself in the lead session. It pollutes your context and skips review.

**The breaker** (round 5 still open): stop dispatching and adjudicate each finding.
Contestable or wrong → park with a ruling. Real but nothing builds on it → park as real and
deferred. Real and load-bearing → rule on the smallest change that unblocks dependent work
and carry it into the next dispatch. Every adjudication is a ledger line, and silent
discards are forbidden.

## 9. Parallel work

- Parallelise only independent tasks: no shared files, no shared mutable state, their
  interfaces already written. A debugging fan-out (one worker per independent failing
  subsystem) is a classic good case. Related failures are not independent.
- Code-writing workers in parallel each get `isolation: "worktree"`. Read-only research
  can share the tree.
- About 4 at once. Start them in one message; start the next as each returns.
- While workers run, do lead work (next brief, ledger, review packages). Never poll and
  never guess a result before its notification arrives.
- A follow-up on a finished worker's own work goes to that worker (SendMessage), within the
  limits of § 8.
- Parallel workers save time, not tokens. Use them when the client wants speed or the
  contexts are really separate, and size each task to finish under 100k of context.
- Integrate one branch at a time, against the contracts, then run the full quality gate.

## 10. Final review and finish

1. Run every check the plan's closing section names.
2. Whole-branch package: `company.py review-package <project> <merge-base> HEAD --name final`.
   Dispatch the final reviewer (`task-reviewer.md` in *final* mode) on the most capable
   allowed model, pointed at the ledger's deferred minors and parked items.
3. Findings → **one** fix worker with the complete list (not one per finding), then
   **one** scoped re-review. Residuals are adjudicated as in the breaker; there is no
   second wave.
4. Run `quality_gate.py` and the runtime checks yourself (house-standards § Verification).
5. Handover includes **"Rulings I made"**: every `Ruling:` ledger line, in order.
6. Finishing the branch: verify tests, then offer the client: merge locally, push and
   open a PR, keep the branch as is, or discard (discard needs the client to type the
   confirmation). Never delete files the work didn't create.

## 11. Rationalisations to refuse

| Excuse | Reality |
|---|---|
| "Close enough on spec" | Spec gaps mean not done. Fix it, or reach the cap and adjudicate. |
| "I'll fix it myself; dispatching is overhead" | Lead fixes skip review and fill your context. Resume the implementer. |
| "One more round will converge" | Past the cap the failure is structural. Adjudicate. |
| "The fix was tiny, skip the re-review" | Unreviewed fixes are how regressions land. |
| "The context is fine, one more milestone in this session" | Run `token_report.py`. Above the limit, every further call pays for everything before it. |
| "Ledger bookkeeping is overhead" | It is the only thing that survives compaction. |
| "The worker spawned its own reviewer, extra assurance" | It's a duplicate seat. Flag it as a defect. |
