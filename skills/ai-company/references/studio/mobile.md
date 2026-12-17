# 📱 Remote — modelled on pingdotgg/t3code

From the video: T3 Code runs Claude Code and Codex (and others) together in one screen,
also from the browser and the phone. Mid-task you can switch the model (e.g. hand the
task from Claude to Codex). Start work at your desk, keep approving it from your phone on
the bus — without opening the laptop. A free T3 Connect account links your phone to up to
three machines.

## In this environment
Claude already runs in the cloud and is reachable from web, desktop and the mobile app,
so "remote" means:
- **Start anywhere, continue anywhere**: long jobs keep running; the user returns from
  any device and sees the task list and results.
- **Approvals from the phone**: held decisions are asked as tappable multiple-choice
  (AskUserQuestion) — e.g. "Continue?  ✅ Approve / ⏸ Stop".
- **Their computer**: reachable while the Claude desktop app is open and online there
  (device shell, computer use, built-in browser). If not reachable, say so and continue
  with cloud-side work.
- **Switching model/agent**: if the user wants another model, tell them they can switch
  the model in the app; for other agents (Codex etc.) suggest t3code itself.
- **Notifications**: push notifications reach the phone only if enabled in the Claude app.

## From t3code (MIT)
- One server, many surfaces: the same session from desktop, browser and phone. Design
  long jobs so any surface can pick them up: state lives in `Status.md` and
  `.company/ledger.md`, not in one window.
- Bring your own subscription and agent: switching model mid-task is normal. Write
  handoffs (HANDOFF.md) so a different model or agent can continue cold.
- Safety when driven remotely: never kill processes by pattern, never write to the
  user's live app data, never bake dev URLs into builds (house-standards).

## Phone-friendly style
Result first, one screen long; links/artifacts that open on mobile.

## Quick commands
| Message | Meaning |
|---|---|
| `status` | one line per active task |
| `ship it` / `approve` | approve the pending plan or held decision |
| `stop` | halt, report what's done |
| `team: <job>` | run the job through the AI-company triage |
