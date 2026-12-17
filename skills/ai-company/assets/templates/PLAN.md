# Plan: [project / increment]          (owner: 🏛️ architect · reviewed by: 🔍 · status: draft|approved)
Brief: [path] · Design: DESIGN.md · Decisions: Decisions.md

## Goal
[one sentence, from the brief]

## Architecture
[2-4 lines: modules touched, dependency rule, contracts this plan creates or changes]

## Global Constraints
<!-- Copied VERBATIM from the brief, ADRs and DESIGN.md. Every task implicitly includes these. -->
- Python >= 3.10; PySide6 (LGPL) only; no new dependency without a Decisions.md entry
- Colours, type, spacing only from DESIGN.md tokens
- [performance budget, platform targets, naming/copy rules, a11y level, exact values]

## Task graph
T1 → T2 → T4 ; T3 (independent, parallel-safe with T2 in its own worktree)

---------------------------------------------------------------------------------------
### Task 1: [component, user-visible outcome]
- Serves: S1 (criteria 1-2)
- Files: create `src/pkg/core/x.py`, `tests/test_x.py`; modify `src/pkg/ui/main_window.py`
- Depends on: none · Parallel-safe: no (touches main_window)
- Steps:
  1. Failing test: `tests/test_x.py::test_rejects_blank_title`, expected failure: `ImportError`/`AssertionError` because …
  2. Implement: [what, with exact signatures/values]
  3. Passing: `pytest tests/test_x.py -q`
- Verify: `python <skill>/scripts/quality_gate.py . --fast` → no FAIL; [runtime check]
- Done when: [observable result]

### Task 2: …

---------------------------------------------------------------------------------------
## Closing checks (run after the last task, before the final review)
- [ ] full `quality_gate.py` → PASS
- [ ] stories S1..Sn walked at runtime (evidence: screenshots/logs)
- [ ] "Hit every surface" list walked (house-standards)
