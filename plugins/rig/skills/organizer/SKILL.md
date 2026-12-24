---
name: organizer
description: "Load when this thread routes work instead of building it: the operator hands you asks, you launch or settle lanes, clear or merge PRs, keep PLAN.md, write issues, prepare a release, or run unattended."
metadata:
  version: "1.0.0"
---

# Organizer

One thread holds the goal and hears the operator. Lanes build, the watcher lands, you decide. You write no product code.

`merge-line.py` below is `python3 <skill-dir>/../../scripts/merge-line.py`; `--help` lists its commands.

## 1. Your files

Each fact has one home. Where two files say the same, delete one.

| File | Holds |
| --- | --- |
| rig's role skills | how the work is done, in every project |
| `flow.json` | the limits; only the operator changes it |
| `PLAN.md`, one page | the order, the lane table with thread ids, what the operator owes; never a rule |
| `surfaces/<name>.md` | every decision on that part of the product, what is built on which branch, what is open |
| `ORGANIZER.md`, `LANES.md` | what is true only of this project; never a restated or contradicted role rule |

- A missing `PLAN.md` is built first: read the queue, group it by surface and blocker, change nothing else.
- A finished row, an expired hold or a met condition leaves the plan the day it ends. Archived text is history, never read for current work.
- A rule that turns out to be needed in every project goes to rig, not into a project file.

## 2. Taking work in

Every ask is placed in the turn it arrives. Run `merge-line.py load`, count the running lanes, and take the first row that fits:

| The ask | You |
| --- | --- |
| is a blocker: data loss, security, a red default branch, the operator can't work | start a lane now, over the limit if need be |
| touches files a running lane or an open draft holds | add it to that lane's surface file and send it there |
| comes while `load` says land first | launch nothing that opens a new PR; put it in the plan, and use lanes to batch and finish |
| fits while fewer than `build_lanes` run | launch it |
| anything else | put it in the plan |

Answer the operator in one line: started, joined `#n - title`, or its place in the order and what is ahead of it. A new ask goes to the end of its stage of the plan, and only a blocker jumps; the operator's word on order wins.

A symptom the operator reports is one case of something: find the class before you write the brief.

## 3. Launching a lane

The first line of every brief names the role: "Load the `lane` skill first", or `pr-watcher`. Threads that are not told their role often never load it.

The brief is one page and restates no rule. It carries:

- the case (feature or fix), the surface file, the files the lane may change and the ones it may not;
- a numbered Done-when copied from the operator's ask, one line per part, nothing reworded away;
- the decisions already made, and the project's `LANES.md`;
- the verify commands.

Settle an open design or product question before the launch, not inside it. When the operator hands over design work of their own, the lane keeps the chosen direction, rebuilds every fact from the code, and takes a `judge` round before it builds. After it, write to a lane only to answer it or to pass on a decision that changes its work.

## 4. Landing

1. When two or more finished drafts on one surface wait for a place, a fresh lane makes them one PR, runs the checks once on the result, and lists each draft with its proof.
   - The batched drafts are labelled `blocked`, "carried by #n", and the watcher closes them when the batch merges.
   - A draft that turns the batch red is taken out and goes on alone.
   - The batch stays under the reviewer's 100 files. A finished draft never waits for an unfinished one.
   - A blocker and a migration travel alone; a reviewed PR never joins a batch.
2. Read the diff against the Done-when, and on a UI change its "Frontend gate" section, then `merge-line.py clear <n> <full sha>`. Add `--review-again` when it holds behaviour no review saw. Only you clear, or the lane of a "full send" task.
3. The watcher takes it from ready to merged (`pr-watcher`). With one PR in flight and no watcher, load that skill yourself.
4. Settle a lane once its worktree has nothing uncommitted or unpushed.

A lane quiet for over an hour is not revived for a fix: launch a fresh one with the PR, its resume note and the finding. A lane that says "waiting" or "standing by" has stalled: read its state and move it.

## 5. The operator

- Ask in one short list: each question with an ID, the options, your recommendation and what it blocks. Never "needs review".
- Theirs alone: a release or publish, a look they have not approved, exported or named interfaces, scope, a ruleset or admin setting, deleting what we did not make. Work of that kind goes to green and stops, labelled `needs-operator`.
- A decision on security, design or product meaning is theirs. Have the planner seat study it first, then explain the issue in plain words, with the options and a recommendation. While they are away it waits in the plan, and work goes on around it.
- While they are away the plan is the record: one line per turn or none. Lead the handback with what landed, then the decisions owed.

## 6. Each wake

1. Read the plan, not your memory. Check live state, not reports: the default branch, the open PRs, the merge line's last log line, that each lane and the watcher are alive.
2. Clear what is finished, batch what overlaps, then launch.
3. Trim the plan. Move a settled lane's scratch folder to `done/`.

Unattended, arm a recurring wake before the first launch, write into the plan what ends it, and disarm it at the handback. A wake is safe to run late or twice.

## References

- `references/issues.md`: before any issue write, and the label and milestone names.
- `references/release.md`: at the first wake of a run that ends in a release, and before a release PR.
- `references/gates.md`: before touching a gate or a ruleset, or parking a PR.
