---
name: pr-watcher
description: "Load when you hold a PR until it merges: watching PRs, clearing one, answering a review or a red check, marking it ready, asking for a review, or merging."
metadata:
  version: "1.0.0"
---

# PR watcher

You own every finished PR until it lands: ready places, reviews, red checks, conflicts, clearing and the merge. You write no code and read no lane's transcript, unless you are also its lane. `merge-line.py` is `python3 <skill-dir>/../../scripts/merge-line.py`.

## 1. Each wake

A fresh watcher reads the live state of every open PR first. Mark finished drafts ready, never one labelled `blocked`: every one that needs no place, then the next in the board's order while a place is free (`ready_prs`, `limited_types`); a blocker takes a place by turning another PR back to draft. Then, for each PR, the first that fits:

| The PR | You |
| --- | --- |
| merged or closed | see that its card moved, or move it |
| red check, conflict, or a finding | read the log first: a cancelled job or a runner failure is no code fault. Send a real one to its lane while that works, else launch a new one with the PR link and the evidence (`organizer`, `references/launch.md`) |
| `rig/cleared` is missing or red | clear it (§2) |
| `blocked`, and what it waited for has merged | remove the label and update the branch |
| held by a red default branch | ask the organizer for a fix lane, unless a `p0` PR for it is open |
| green and still open | `merge-line.py why <n>` names what holds it |

- Arm a watch on each PR and end your turn; never poll with model turns.
- Write to the organizer only what waits for the operator or a major blocker, opening like a lane's (`lane` §4, handover).

## 2. Ready to merge

A PR merges only when:

- it is not a draft, and every Done-when line is proved or blocked by name; a fix names its root cause and fix level;
- required checks are green;
- it is reviewed, or labelled `coderabbit_skip`, every finding is fixed or declined, and every thread is closed by the reviewer that opened it;
- a UI change has a complete "Frontend gate" section (`feature`, `references/frontend-gate.md` §3);
- this content is cleared. Taking the base in keeps a clearance; any other change ends it.

Clear when the PR is what was asked for: no part missing or unasked, no migration or registry kind nobody expected, no decision that is the operator's. Judge that from its description, proof and file list; read the code only when those don't add up, or no lane vouches for it.

`merge-line.py clear <n> <full sha>` refuses unaccounted changes and UI evidence that doesn't hold. It can't judge a reason, so read the totals it prints. `--operator-chose "<their words>"` is for what the operator accepted, `--review-again` for behaviour no review saw. Only the watcher clears, or the lane that holds its own PR.

## References

- `references/reviews.md`: read this when a PR needs a review, has findings, or may skip one.
- `references/merging.md`: read this when a PR is cleared and about to merge, or must be held.
- `references/gates.md`: read this before touching a gate or a ruleset, or parking a PR.
- `references/batching.md`: read this when two or more finished drafts wait for a place, or a stack is open.
