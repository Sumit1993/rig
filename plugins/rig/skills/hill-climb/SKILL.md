---
name: hill-climb
description: "Use when asked to hill-climb a product or surface: agents fix it category by category until judges score every category at or above a bar."
metadata:
  version: "1.0.0"
---

# Hill climb

Lanes improve a product until judges score every category at or above a bar.

**Set the bar from a survey.** Research every surface first (`feature`, step 2). For each category, write numbered bar items, a "beats it" line and a rubric at 5, 8.5 and 10. The target is to be as good as or better than the tool the user would otherwise open, never a copy of it.

**Keep requirements as data.** Each requirement or condition is one entry in a single climb file:
- the operator's words and the date;
- the surfaces it covers;
- how to simulate it;
- a stamp that proves it ran;
- a threshold;
- a CI case, owed later.

Generate the bar tables, judge prompts and lane briefs from that file; never retype them. A requirement the operator states mid-climb goes into the file in the same turn. A score on a condition whose stamp is missing reads "not tested".

**Use one simulated environment.** It is one command that builds the app, stages each condition and prints a sheet for judges. Judges, testers, Playwright and CI all use it. It lives in the product repo; if it is missing, build it first. Do the same for a runtime registry of the product's kinds and options: a feature is done only once it is declared there. Enforce rules in code (generated ids, lint rules, ratchets that only shrink), not in prose.

**Climb mode.** Every fix lands on one integration branch, with no PRs, no new tests and no CI until the bar is met. Each change passes typecheck, the static checks (including a conflict-marker guard) and the existing tests in the folders it touched. Re-run that gate after every merge. Lanes are host delegates, one surface per lane.

**Judge at each checkpoint.** Reseed the environment, with real agent threads beside the fakes. Then run these judges in parallel:

| Judge | Who | What it does |
| --- | --- | --- |
| First | Opus 5.6 at `medium`, fresh | Scores each category from the running app. |
| Second | GPT-6.2 Astra at `medium`, fresh | The same, without seeing the first one's scores. |
| Cold-start tester | A fresh agent | Reports what was odd, misleading or confusing, and whether a new user would try the product. |
| Stranger | A fresh agent | Plays freely for 5 minutes, then answers "what is this app for?". |

The operator vetoes from a contact sheet before any score is posted.

Do not send a judge prompt unless it has all of these:
- reference shots for each category, or an explicit "none";
- calibration anchors (each judge scores the reference apps blind, and gaps over 1 point are reconciled once);
- a merge rule fixed before scoring;
- a stop rule.

Also include:
- a recall test with planted defects;
- a list of what changed since the last scoring;
- the known false alarms;
- write access to a disposable server.

Each score has a "vs reference: behind / at par / ahead" column. 8.5 needs at par, and 10 needs ahead. Credit only what was seen working, never what was read in source. Rebuild the prompt from the climb file every time, never by copying the last one.

Judges read screens, never the diff: code review is CodeRabbit's, on the PRs.

The default merge is the average of the two judges, plus a fix-list entry for each flaw below the bar that is backed by a screenshot; check a flaw on screen before acting on it.

There is no fixed number of rounds. After each one, tell the operator what it found, what you fixed and what another would show that a script can't, and they decide. A serious fault (`feature`'s frontend gate, §2) left in needs their yes.

**Distribute once the bar is met.** Cut the integration branch into PRs by surface, each within CodeRabbit's file limit (`pr-watcher`, `references/reviews.md`). Write the tests now, starting with the CI cases owed, then follow each through merge (`lane` §4).

**Failures to design out:**
- Check a lane's real state before reporting it. A lane can end its turn mid-suite or die while it is still listed as running.
- Kill by PID, never by image name.
- After an outage or a rate limit, check each failed lane, then resume it from its own git state.
- Verify a measurement before acting on it. A first-page-only script once reported a false bottleneck.
- Run screenshots against a production build; the dev server crashes under them.
- Tools listen on loopback by default.

**Adapting to a product:** the bar shape, the judges, climb mode and requirements-as-data are generic. The categories, reference apps, simulators and registry kinds belong to the product. A product with a UI keeps its surveyed categories; for each, the matching rows of `feature`'s frontend gate reference pick the review guidance its judges read, and slip-proofing is a criterion in every category. Each judge runs `feature`'s UI checks before scoring, and a failed check goes on the fix list whatever the score. Each judge loads that guidance itself, as skills where its harness has them, and lists what it loaded in its report. Judges load review guidance only, never a skill that writes code.
