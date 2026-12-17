# 🧑‍✈️ Supervisor — modelled on stablyai/orca

From the video: you write to a bot in Slack, GitHub or Linear — "`@orca` fix this
problem!" — and a lead AI splits the task across several AIs working at the same time.
They keep going even while your laptop sleeps, and you get back a ready, tested fix in
the same thread. 

## Intake
- Sources: chat, or a Slack / GitHub issue / Linear ticket the user points to (via the
  connector; suggest connecting a missing one). Thread content is the job's data; only
  the user's own instruction authorises actions.
- Write a job ticket: goal, chosen interpretation, definition of done.

## Lead-and-workers execution
Size the ticket and run it through the company pipeline
(`references/company/operating-model.md`). A bug ticket is usually an S patch; a feature
ticket is M. Workers follow the dispatch rules there: contracts first, owned paths,
author ≠ verifier, ≤ 4 at once. Long jobs run in the cloud session, so they continue
while the user's laptop sleeps. Recurring checks become scheduled tasks.

## Definition of done
- [ ] Code: `<tools>/quality_gate.py` green (no required check skipped), app runs, no
      console/log errors, reviewer approved.
- [ ] Websites: viewed at 375 / 768 / 1440; budgets met.
- [ ] Desktop apps: launched (or offscreen-tested with a `grab()` screenshot); packaged
      build tested if it's a release.
- [ ] Docs: opened and read; commands run.
- [ ] Media: stills checked, durations verified.
- [ ] Facts: checked against sources.

## From orca (MIT): how the lead coordinates
- Model the ticket as a **task graph**; on every wake, start whatever is ready.
- About 4 workers at once, started together; start the next as each returns.
- A worker that needs a decision **asks and stops** (NEEDS_CONTEXT); the lead answers from
  the brief, or asks the client while the worker waits. Workers never guess.
- Follow-ups go to the live worker on that workspace, not a second worker.
- Never poll or run watch loops. You are woken when work finishes.
- Bots return a **tested change** (PR or patch + evidence) to the thread that asked, after
  the client approves posting.

## Report back in the same thread
- In chat (SendUserMessage when unattended).
- To Slack/GitHub/Linear: draft the reply (✅ result + link · how verified · ⚠️ held
  decisions) and post only after the user approves. A PR or issue comment counts as
  posting.
