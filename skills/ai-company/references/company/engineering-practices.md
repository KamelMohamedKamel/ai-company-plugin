# Engineering practices: the company handbook

Every seat that writes, tests or reviews code follows these. Adapted from obra/superpowers
(test-driven development, systematic debugging, verification before completion, receiving
code review; MIT) and kajisho5/ffmpeg-skill's engineering skills (sibling sweep, verifying
external behaviour, destructive operations, defect reports, reproducing CI locally, build
artifacts; MIT). See `NOTICES.md`.

## Contents
1. Test-driven development
2. Systematic debugging
3. Verification before claiming anything
4. Probe external behaviour before depending on it
5. Sibling sweep: one bug report → every place it lives
6. Guard destructive operations
7. Receiving review feedback
8. Writing defect reports
9. CI parity and build artifacts

---

## 1. Test-driven development

**No production code without a failing test first.** Code written before its test is
deleted and rewritten from the test. Don't keep it "as reference".

Red → green → refactor, and watch each step:
1. **RED:** write one minimal test for one behaviour. Run it and see it fail *for the
   expected reason* (a missing feature, not a typo or import error).
2. **GREEN:** write the simplest code that passes. Run it and see it pass, with the rest
   still green.
3. **REFACTOR:** clean up with the tests green. No new behaviour here.

Good tests: one behaviour each ("and" in the name means split it). The name describes the
behaviour. They assert real behaviour, not that a mock was called, and test-only code
stays out of production modules. Before writing a test, name the production change that
would make it fail. If you can't, the test asserts nothing.

Implementers record TDD evidence in their report: the RED command and failing output,
then the GREEN command and passing output.

Exceptions only with the client's say-so: throwaway prototypes, generated code, pure
configuration.

## 2. Systematic debugging

**No fix without a root cause.** Four phases, in order:
1. **Investigate:** read the whole error and stack trace, reproduce it reliably, check
   recent changes (`git diff`, new dependencies, config). In multi-layer systems
   (CI → build → signing, UI → service → DB), log what enters and leaves each boundary
   once to find *where* it breaks before asking *why*. Trace the bad value backwards to
   where it originates, and fix it there.
2. **Compare patterns:** find similar working code in the same codebase, read the
   reference implementation completely, and list every difference.
3. **Hypothesise and test:** one written hypothesis ("X is the cause because Y"), the
   smallest change that tests it, one variable at a time. If it's wrong, form a new
   hypothesis rather than stacking fixes.
4. **Fix:** write a failing test that reproduces the bug, make one change at the root
   cause, then verify. No "while I'm here" edits.

**After three failed fixes, stop.** Each fix revealing a new problem somewhere else means
the architecture is wrong, not the patch. Raise it with the lead or architect before fix
number four. Red flags that you skipped the process: "quick fix for now", "just try
changing X", "it's probably Y", proposing a fix before tracing the data flow.

For flaky timing, wait on the actual condition (`qtbot.waitUntil`, Playwright auto-wait,
polling with a deadline), never a fixed sleep.

## 3. Verification before claiming anything

Before any claim of "done", "fixed", "passing" or "works":
1. **Identify** the command that proves the claim.
2. **Run** it fresh and in full, not a cached or partial run.
3. **Read** the whole output: exit code, failure count, warnings.
4. **Compare** the output to the claim. If they differ, report the actual status with the
   evidence. If they match, state the claim *with* the evidence.

"Should work", "looks correct", "probably fixed" and a worker's own say-so are not
evidence. Tests passing doesn't mean the requirements are met either: re-read the
acceptance criteria and check each one. Then do the runtime check from house-standards.

## 4. Probe external behaviour before depending on it

Most integration bugs are an unchecked belief about someone else's system: a status code,
a parameter name, a response shape, a library default, what a build backend put in the
wheel. Before writing code against it, run a throwaway **probe** that asks the real system
the exact question, in seconds:
```bash
python -c "import somelib, inspect; print(somelib.__version__, inspect.signature(somelib.f))"
python -c "import urllib.request as r; print(r.urlopen('https://api.example.com/v1/things/1').status)"
python -m build && python -m zipfile -l dist/*.whl
```
Probe the exact call you are about to write (same endpoint form, version, spelling), not
the documented example. Record surprising answers in `Decisions.md`.

## 5. Sibling sweep: one bug report → every place it lives

A reported bug names one screen and one input, but it almost never lives only there.
Before writing the fix:
1. Reproduce the report exactly as written.
2. **Name the class** in one sentence that doesn't mention the reported place, e.g.
   "user text containing an apostrophe reaches a template unescaped", or "an empty list
   reaches code that indexes [0]".
3. Sweep every entry point with that property (grep the shared helper's callers, run the
   same input through every form, command or dialog) and list all the hits.
4. Fix it where the siblings meet (the shared helper) when there are several, and add a
   test per sibling.

## 6. Guard destructive operations

For anything that deletes, overwrites, migrates, rewrites history, or turns a
user-supplied name into a filesystem path:
- **Refuse, don't warn.** A violated precondition returns an error and changes nothing.
  No `--force` that turns the guard into documentation.
- Put the guard before the first mutation, not halfway through.
- Check the structure, not the string: resolve paths and confirm they stay inside the base
  directory (`Path.resolve()` + `is_relative_to`), and confirm the target is the dedicated
  thing you expect.
- Make it undoable where you can: a backup before a migration, a trash folder or undo
  stack for user deletes, atomic writes (temp file + `os.replace`).
- Test the refusal paths, not only the happy path.

## 7. Receiving review feedback

Read all of it first, then restate each item in your own words (or ask). Check it against
the codebase, then decide whether it's technically right *for this project*. Implement
items one at a time, each with its test. Push back with evidence when a suggestion breaks
existing behaviour, conflicts with an approved decision, adds unused "professional"
features (YAGNI), or rests on missing context. Never agree performatively ("Great
point!"); acknowledge correct feedback by fixing it and saying what changed.

## 8. Writing defect reports

**Report the claim you measured, at the layer you measured it.** An internal oddity is not
a user-facing bug until you reproduce it through the public entry point the title names.
Before filing: run the repro at that outermost layer, check that the code path is
reachable from a real entry point, and check `Decisions.md` and the docs for a deliberate
decision. Title by what the user sees. Include exact steps, expected vs actual,
environment, and evidence. If you later find the report overstated, correct it in place.

## 9. CI parity and build artifacts

- **Reproduce CI locally from the workflow file**, not from habit or the Makefile: copy
  the exact commands and their order, the paths each is scoped to, test selection
  (markers, `-k`), the `env:` block and the tool versions from `setup-*`. Each of the four
  is a separate way to get a wrong local answer.
- **The build is a gate on what ships.** A build step that warns and exits 0 on a missing
  input is not a gate: missing inputs fail the build. Size checks get a lower bound too (an
  empty bundle is "small"). Smoke-test the built artifact (import the wheel, launch the
  frozen app with `--version`, load the built site), not the source tree.
