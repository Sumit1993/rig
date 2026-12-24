---
name: autopilot
description: "Load before any run that outlasts the operator's attention: unattended, overnight, autonomous, \"keep going while I'm away\", or a scheduled or cron-driven loop."
metadata:
  version: "5.0.0"
---

# Unattended run: holding a long autonomous session

One seat holds the goal across every wake-up. Every other seat is disposable. Assumed and not repeated: `babysit-pr` for one PR's lifecycle.

## 0. The first tick: arm the wake-up, then write the plan file

### Arm the wake-up

Nothing is dispatched until both exist. With nothing to wake the seat the run is one turn long: arm a recurring scheduled task, hourly, each run a fresh session told to read the plan and act on everything due since the last tick.

1. List the scheduled tasks after, to confirm.
2. Ticks never stack, and a tick must be safe to run late or twice: it checks live state.
3. Record the task in the plan beside the condition that ends it.

### Write the plan

The plan is `PLAN.md` and the surface files (`AGENTS.md` §Environment). `PLAN.md` holds the order, the lane table with each lane's thread id, decisions owed, and the PRs in flight. If it does not exist, building it is the rest of the first tick: read the queue without touching anything, group into waves by blockers, and give each surface its file.

The plan has one order. Each new operator ask goes to the end of it unless it is a blocker; anything archived is history and never read for current work.

One ID space per run: every question to the operator, from any seat, carries an ID unique in the plan. An answer without an ID is matched by its content.

Near the end of the window, take work only to a state that is safe to leave: pushed, commented or parked, never mid-merge or mid-rebase.

## 1. Lanes

### The brief

It never restates what the launch already set: the thread's name, model, effort or checkout. It carries:

- the surface file, the files the lane may change, and the files it may not;
- the verify commands the lane runs itself, and a numbered Done-when (`work` §2, which every lane loads, with its case named; a frontend change adds `work` §4);
- "check each fact against the code or a primary source before relying on it, this brief's included, and mark what you could not confirm";
- "abort and report rather than improvise" on a conflict or a gate still red, and keep working on what a question does not block.

### Handover

A build lane ends when its branch is pushed, a draft PR is open, every Done-when line is proven or blocked by name (`work` §2), and the PR body carries a resume note: what is done, what is left, the traps, the checks run. It updates its surface file, reports done, and stops. It never waits for CI, a review or a merge. The organizer checks that nothing in its worktree is uncommitted or unpushed, then settles the thread.

A lane writes to the organizer three times at most: blocked, a decision needed, done. Nobody sends an acknowledgement or a progress report.

### From draft to merged

1. When two or more finished drafts on one surface are waiting for a place, a fresh lane makes them one PR: it merges their branches, runs the checks once on the result, and lists each draft with its proof. Its drafts are labelled `blocked`, "carried by #n", from the start. A finished draft never waits for an unfinished one, and the batch stays under the reviewer's file limit. A draft that turns the batch red is taken out, loses the label and goes on alone, so the drafts close only when the batch merges. A blocker and a migration travel alone; a reviewed PR never joins a batch.
2. The organizer reads the diff against the Done-when and clears it (`babysit-pr` §Merging).
3. The watcher takes it from ready to merged (`babysit-pr` §Waiting), in the plan's order.

### Threads

- A lane active within the last hour takes a fix to its own work. Past that its prompt cache is gone: launch a fresh lane with only the PR, its resume note and the finding.
- A lane that stopped on a provider error gets "continue" after 10 minutes, and again every 10 minutes; past an hour idle, the rule above.
- Work the operator does in their own thread is not routed to a lane. When they hand design work over, the lane continues the chosen direction, rebuilds every fact from the code, and takes an adversary round before building and a taste review before its PR leaves draft.

## 3. The stall rule: a wait has to hold the turn

A lane that returns "standing by" or "waiting for" has stalled: read its state and resume it. Where nothing can wake the seat, a wait is real only inside its own turn, keyed on durable evidence with a deadline. Where the harness wakes an idle thread on an event, arming the watch and ending the turn is the wait. Anything armed to watch one piece of work is torn down when that work ends.

## 6. Ask the planner seat when the call is a judgement

Architecture, security, product semantics and any dilemma where two rules point opposite ways go to the planner seat (`AGENTS.md` §Seats) with the decision, the constraints and the options; reuse one planner within its prompt-cache hour. A ruling you disagree with is still the ruling: record the disagreement in the plan and park it (§10, park for sign-off).

## 7 to 10. Gates, merges, bypasses, sign-off

Read `references/gates-and-merging.md` before touching a gate or a ruleset, merging anything, or parking a PR. The short form:

- A broken gate: ask whether it should exist, and prefer a setting to a workflow (§7, flip the setting).
- Merging is `babysit-pr` §Merging; what an unattended run adds is §8.
- Never bypass a gate (`--admin`, `--no-verify`, skip flags). Escalate (§9, never bypass).
- Work that changes what the operator sees or owns goes to green and stops; comment on a diverged PR instead of closing it (§10, park for sign-off).

## 11. Near-silence once the operator is away, then the handback

While the operator is away the plan is the record; a tick reports one line or nothing, and what needs the operator goes in the umbrella issue's `PARKED:` comment. The handback is a fixed shape: one table row per PR (number, state, head SHA), then one line per decision owed, then the delta from the PR bodies. Lead with what landed. A lane that refused an unsourced order is reported as correct.

## 12. Merged is not shipped

The queue ends when merged work reaches users, not at the merges. Write the release cadence into the plan at the first tick:

- Prepare a release PR for the operator when a milestone's rows merge and the gate passes.
- A merged install, upgrade, data-safety or privacy fix forces a patch release within 48 hours.
- Docs and site PRs that wait on a release merge in the hour it ships.

After a release merges, follow its release run until the release page and the package registry show the version. Prove each release on its shipped artifacts through the public front door, on a clean machine: site, download, install, open, switch channel, upgrade. A script does it, not a lane's own tests. A release that fails the gate is a blocker for the next tick.

## Wake-up checklist (each tick)

1. Read the plan. It holds the state, not your memory. Confirm the wake-up is armed.
2. Check real state, not reports: the default branch, each open PR, the merge line's last log line, and that every lane and the watcher are alive.
3. Getting changes through comes first: clear what is finished, batch what overlaps, then launch lanes up to `build_lanes`.
4. Check the release cadence (§12, merged is not shipped).
5. Trim: a finished row, an expired hold or a met condition leaves the plan this tick, and a settled lane's scratch folder moves to `done/`. One log line per action; one line to the terminal.

Hand back on a hard blocker or when the work has shipped (§12), not on a timer. Disarm the wake-up and every other watch, and leave the decision list first: each entry a question, its options, and what it blocks.
