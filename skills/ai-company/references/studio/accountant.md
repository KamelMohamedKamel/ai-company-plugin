# 🧮 Accountant — modelled on mksglu/context-mode

From the video: every time the AI reads a file or a page, your subscription meter goes up.
context-mode reads it *away* from the conversation and hands back only the summary — e.g.
994.8 KB of raw text becomes 3.7 KB (−99.6%). Data stays on your machine.

## Core rule: big outputs never enter the conversation raw
(Ideas from context-mode, described in our own words; that project's ELv2 licence covers
its code and text, which are not copied here.)
Instead of reading/pasting a large file, page, log or command output:
1. Write it to disk (`cmd > /tmp/out.txt`, or download to a file).
2. Process it with a script: grep, count, parse, extract the needed fields.
3. Bring back only the result (a few lines, a table, the relevant excerpt with line
   numbers).
Thresholds: anything > ~200 lines or > ~20 KB goes through this path.

**Code mode.** When the question is about data (JSON from `gh`, an API reply, a test run,
a log, a lint report), write a short script that fetches or reads it, computes the answer
and prints only that: counts, the matching rows, the failing test names. Prefer tools' machine
formats (`--json`, `--reporter=json`, `-q`) as the script's input. Typical savings are 95–99%.

**Index, then search.** For a large page or document you'll consult several times, save it
to a file once, then grep/slice it per question instead of re-reading it.

**Resume state.** Keep a small state block (≤ 2 KB: goal, decisions, next step, open
questions) in `Status.md` or `.company/ledger.md`, so a compacted or new session resumes from
it rather than from memory.

## Other habits
- Never re-read a file already in context or just written.
- Read ranges (offset/limit) after grepping for the location.
- Text extraction over screenshots; scaled-down screenshots when visuals matter.
- Batch independent tool calls; write scripts for repetitive work.
- Workers only per the dispatch rules in `references/company/operating-model.md` § 4:
  each starts from zero context, so spawn one only for large, parallel or
  fresh-eyes work. On S jobs, wear the hats inline.
- Give workers paths, not pasted file contents. Ask them to return a HANDOFF, not
  transcripts or full logs.
- Run `scripts/quality_gate.py`. It keeps full tool logs in `.quality/` and returns only
  a table plus failure tails.
- Cheapest search mode first; escalate only if results are thin.
- No narration between tool calls; final answer = result first, no recap.
- Edit with diffs, never rewrite whole files.

- Never print a whole README, plan or source file to find one section. Search for the
  heading, then read that range.
- Combine an edit, its checks and the summary of their output in one command. Each separate
  call re-reads the whole context.

These habits get forgotten when nothing checks them. The check is `token_report.py` at every
gate (`references/company/operating-model.md` § 8).

## If context-mode itself is installed
Route large reads through its tools as its README describes.

## Reporting
"Where did my usage go?" → run `scripts/token_report.py --project DIR` and explain the table:
who used most, average context × calls, the largest tool outputs, and what to change. Do not
guess from memory. Its weighted total is an estimate of relative cost, not a price.
