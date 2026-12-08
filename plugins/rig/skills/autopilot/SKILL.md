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

Nothing is dispatched until both exist. With nothing to wake the seat the run is one turn long. Where an interactive organizer holds the run it is its own wake-up: it keeps a live watch on every ready PR and sweeps on every wake (`babysit-pr` §Waiting), with no scheduled tick. Elsewhere an overnight run arms a recurring scheduled task, hourly, each run a fresh session told to read the plan file and act on everything due since the last tick.

1. List the scheduled tasks after, to confirm.
2. Ticks never stack, and a tick must be safe to run late or twice: it checks live state.
3. Record the task in the plan file beside the condition that ends it.

A run that ends while this session stays open may use an in-session cron instead, never both.

### Write the plan file

`~/ai-context/<repo>/<issue>-<slug>/` holds two files. `responsibilities.md`: duties, merge authority (and where the operator consented to auto-merge), execution and standing rules. `plan.md`, the source of truth for the work: milestones, the queue, the lane table with each lane's thread id, decisions owed, verified environment facts, a running log. If the plan does not exist, building it is the rest of the first tick: read the queue without touching anything, group into waves by blockers, record frozen paths.

The plan is ordered once. Each new operator ask goes to the end of the queue unless it is a blocker; archived plan files are history and never read for current work.

One ID space per run: every question to the operator, from any seat, carries an ID unique in the plan file. An answer without an ID is matched by its content.

Near the end of the window, take work only to a state that is safe to leave: pushed, commented or parked, never mid-merge or mid-rebase.

## 1. The session and its lanes keep to their own worktrees

`AGENTS.md` §Worktrees is the rule. The main checkout belongs to the session. A lane gets an absolute worktree path and stops and reports if it is missing. The stash stack is shared by every worktree, so set work aside with a WIP commit, not `git stash`.

Every git write names its worktree with `git -C <absolute path>`, from the session too.

Every dispatch prompt carries the absolute worktree path, the files, the verify commands the lane runs itself, a report of findings, evidence, SHAs and blockers, "abort and report rather than improvise" on any conflict or gate still red, and what it may not do (merge, close, bypass, edit a frozen path). It tells the lane to verify each fact against the code or a primary source before writing it down, the brief's own included, and to mark what it could not confirm. A lane that is blocked or needs a ruling messages the organizer thread (its id is in the prompt) and keeps working on what the question does not block; it messages no other thread. Product facts in a brief, such as the supported-agent list, come from the code or registry, never from memory or a doc summary. Read each lane's diff against its spec once, at the umbrella.

Every brief tells the lane to load `work`, names its case and carries a numbered Done-when (`work` §2, Done when); a frontend change carries the frontend gate (`work` §4).

Lane threads, from the organizer's side:

- A lane idle past its one-hour prompt cache is never resumed in its thread: launch a fresh one with a resume brief (branch, PR, what is left) and settle the old one. Under an hour, message the thread.
- A lane that stopped on a provider error gets "continue" after 10 minutes, and again every 10 minutes; past an hour idle, the rule above.
- Launch lanes one at a time, each running before the next.

The organizer settles a lane's thread as soon as its work is done, from the thread ids in the lane table. Work the operator does in their own thread is not routed to a lane. When they hand their design work over, the lane continues the chosen direction, rebuilds every fact from the code and drops what it cannot verify, and takes an adversary round on the direction before building and a taste review of the result before its PRs leave draft; the organizer then merges without the operator.

## 3. The stall rule: a wait has to hold the turn

A lane that returns "standing by" or "waiting for" has stalled: read its state and resume it. Where nothing can wake the seat, a wait is real only inside its own turn, keyed on durable evidence with a deadline. Where the harness wakes an idle thread on a PR event, arming the watch and ending the turn is the wait (`babysit-pr` §Waiting). Evidence readable only through an MCP call is watched by the wake-up tick, not a monitor.

Anything armed to watch one piece of work is torn down when that work ends; record it in the plan file's lane table beside what it watches.

## 6. Ask the planner seat when the call is a judgement

Architecture, security, product semantics and any dilemma where two rules point opposite ways go to the planner seat (`AGENTS.md` §Seats) with the decision, the constraints and the options; reuse one planner within its prompt-cache hour. A ruling you disagree with is still the ruling: record the disagreement in the plan file and park it (§10, park for sign-off).

## 7 to 10. Gates, merges, bypasses, sign-off

Read `references/gates-and-merging.md` before touching a gate or a ruleset, merging anything, or parking a PR. The short form:

- A broken gate: ask whether it should exist, and prefer a setting to a workflow (§7, flip the setting).
- Arm auto-merge only with the operator's explicit consent (`babysit-pr` §Merging); without it the organizer merges through the gate, and a lane merges only under `full-send` (§8, merging).
- Never bypass a gate (`--admin`, `--no-verify`, skip flags). Escalate (§9, never bypass).
- Work that changes what the operator sees or owns goes to green and stops; comment on a diverged PR instead of closing it (§10, park for sign-off).

## 11. Near-silence once the operator is away, then the handback

While the operator is away the plan file is the record; a tick reports one line or nothing, and what needs the operator goes in the umbrella issue's `PARKED:` comment. The handback is a fixed shape: one table row per PR (number, state, head SHA), then one line per decision owed, then the delta from the PR bodies. Lead with what landed. A lane that refused an unsourced order is reported as correct.

## 12. Merged is not shipped

The queue ends when merged work reaches users, not at the merges. Write the release cadence into the plan file at the first tick:

- Cut a release when a milestone's rows merge and the gate passes.
- A merged install, upgrade, data-safety or privacy fix forces a patch release within 48 hours.
- Docs and site PRs that wait on a release merge in the hour it ships.

After a release merges, follow its release run until the release page and the package registry show the version. Prove each release on its shipped artifacts through the public front door, on a clean machine: site, download, install, open, switch channel, upgrade. A script does it, not a lane's own tests. A release that fails the gate is a blocker for the next tick.

## Wake-up checklist (each tick)

1. Sweep every open PR before anything else (`babysit-pr` §Waiting): getting changes through is the work, not only launching it.
2. Read the plan file. It holds the state, not your memory.
3. Confirm the wake-up is armed (§0, arm the wake-up).
4. Confirm every lane is alive by listing agents; a lane saying "standing by" gets the §3 treatment.
5. Check real state, not reports: default branch SHA, each PR's head SHA, each gate's description string.
6. Dispatch only work whose prerequisites are final, within the lane cap (`AGENTS.md` §Delegation).
7. Check the release cadence: anything merged that §12 says must ship.
8. Trim: a finished row, an expired hold or a met condition leaves the plan file this tick, its `~/ai-context` lane folder is deleted, and anything still owed moves to a live row first. One log line per action; one line to the terminal.

Hand back on a hard blocker or when the work has shipped (§12, merged is not shipped), not on a timer. Disarm the wake-up and every other watch, and leave the plan file's decision list first: each entry a question, its options, and what it blocks.
