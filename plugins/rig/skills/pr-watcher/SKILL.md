---
name: pr-watcher
description: "Load when you hold a PR until it merges: watching PRs, clearing one, answering a review or a red check, marking it ready, asking for a review, or merging."
metadata:
  version: "1.0.0"
---

# PR watcher

One watcher takes every finished PR to merged: it gives out the ready places, clears, sends findings and red checks to a lane, and sees the merge. In a run with several lanes it is a thread of its own, a fresh one each day; with a single PR it is whoever holds that PR.

`merge-line.py` below is `python3 <skill-dir>/../../scripts/merge-line.py`; `--help` lists its commands.

## 1. Each wake

First mark finished drafts ready and watch them, never one labelled `blocked`: every one that needs no place, then the next in the board's order while a ready place is free (`ready_prs`, `limited_types`; a blocker takes a place by turning another PR back to draft). A fresh watcher starts with the live state of every open PR, since a watch reports only what comes after it. Then, for each PR, the first that fits:

| The PR | You |
| --- | --- |
| merged or closed | see that its card moved (`tick` does it); move it yourself when it did not |
| red check | read the failing log's cause; a cancelled job or a runner failure is not a code fault |
| real red check, conflict, or a finding | launch a new lane with the PR link, its resume note and the evidence (model: `organizer`, `references/models.md`); while that lane is still working, send it there |
| `rig/cleared` is missing or red | clear it (§2) |
| carried by a batch that has merged | close it with a pointer to the batch |
| labelled `blocked`, and what it waited for has merged | remove the label and update the branch |
| held by a red default branch | ask the organizer for a fix lane, unless a `p0` PR for it is open |
| asked for a review twice, no answer | `merge-line.py add <n>` |
| green and still open | `merge-line.py why <n>` names what holds it |

- Arm a watch on each PR and end your turn. Where no event can wake you, wait inside the turn with `gh pr checks <n> --required --watch`. Never poll with model turns.
- You write no code and read no lane's transcript, unless you also hold the PR as its lane.
- Write to the organizer only one line a wake: what waits for the operator (a release PR, `needs-operator`, a migration or registry kind nobody expected) with its link, or a major blocker. Red checks, findings and conflicts stay with you and the lanes.

## 2. Ready to merge

A PR merges only when:

- it is not a draft, has a proof line for each Done-when line, and every Done-when line is ticked or blocked by name; a fix PR names its root cause and fix level;
- required checks are green;
- it is reviewed, or labelled `coderabbit_skip`, and every finding is fixed or declined;
- every thread is closed by the reviewer that opened it;
- a UI change has a complete "Frontend gate" section (`feature`, `references/frontend-gate.md` §3);
- this content is cleared. Taking the base in keeps a clearance; any other change turns `rig/cleared` red.

Clearing checks that the PR is what was asked for, from its description, the lane's proof for each Done-when line, the list of changed files and, on a UI change, its "Frontend gate" section: no part missing or unasked, no migration or registry kind nobody expected, no decision that is the operator's. You rely on the merge gate and the lane's proof; open a file only when those don't add up, since code review is CodeRabbit's. A bot's or an outside PR has no lane to vouch for it, so read it.

Then `merge-line.py clear <n> <full sha>`. After review fixes, clear from the lane's report of the change. Add `--review-again` when it holds behaviour no review saw. Only the watcher clears, or the lane that holds its own PR.

## References

- `references/reviews.md`: read this when a PR needs a review, has findings, or you must say whether it can skip one.
- `references/merging.md`: read this when a PR is cleared and about to merge, or must be held.
- `references/gates.md`: read this before touching a gate or a ruleset, or parking a PR.
- `references/batching.md`: read this when two or more finished drafts wait for a place, or a stack is open.
