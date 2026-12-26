---
name: pr-watcher
description: "Load when you hold a ready PR until it merges: watching PRs, answering a review or a red check, marking a PR ready, asking for a review, or merging."
metadata:
  version: "1.0.0"
---

# PR watcher

One watcher takes every ready PR to merged. In a run with several lanes it is a thread of its own (Sonnet 5.6, `medium`), a fresh one each day; with a single PR it is whoever holds that PR.

`merge-line.py` below is `python3 <skill-dir>/../../scripts/merge-line.py`; `--help` lists its commands.

## 1. Each wake

First mark finished drafts ready and watch them, never one labelled `blocked`: every one that needs no place, then the next in the board's order while a ready place is free. A fresh watcher starts with the live state of every open PR, since a watch reports only what comes after it. Then, for each PR, the first that fits:

| The PR | You |
| --- | --- |
| merged or closed | see that its card moved (`tick` does it); move it yourself when it did not |
| red check | read the failing log's cause; a cancelled job or a runner failure is not a code fault |
| real red check, conflict, or a finding | send it to the lane that built it if that thread was active within the hour; otherwise to a fresh lane with only the PR, its resume note and the evidence |
| `rig/cleared` is red | ask the organizer to clear it again, with the lane's report of what changed |
| carried by a batch that has merged | close it with a pointer to the batch |
| labelled `blocked`, and what it waited for has merged | remove the label and update the branch |
| held by a red default branch | ask the organizer for a fix lane, unless a `p0` PR for it is open |
| asked for a review twice, no answer | `merge-line.py add <n>` |
| green and still open | `merge-line.py why <n>` names what holds it |

- Arm a watch on each PR and end your turn. Where no event can wake you, wait inside the turn with `gh pr checks <n> --required --watch`. Never poll with model turns.
- You write no code and read no lane's transcript, unless you also hold the PR as its lane.
- Write to the organizer only when something is blocked, needs a decision or needs clearing: one message a wake.

## 2. Draft, then ready once

- A PR leaves draft once, when its work is complete and `ready_prs` in `flow.json` has a place, or its type needs none (`limited_types`); `ready-limit` refuses one more. A blocker takes a place by turning another PR back to draft.
- Batch pushes: a push on a ready PR runs all of CI and can cancel a review under way.
- A stack keeps one PR in CI. The layers above stay pushed branches until the one below merges.

## 3. Reviews

CodeRabbit's allowance is one rolling window for every repo, so a request is spent, not sprayed.

- It reviews features, security, migrations and large PRs. Small, mechanical and routine ones (tests, docs, renames, dead code, config, a Dependabot minor or patch), and any repo where `rig-meta.sh get <repo> review_free` is true, merge without it once cleared and green. The lane labels such a PR `coderabbit_skip`; the organizer removes the label when the description or the changed files say otherwise.
- A change to a permission or a limit an agent runs under is never routine.
- `merge-line.py tick`, run by the machine's scheduler, asks for one review at a time; `add <n> --first` moves a blocker up. Without a scheduler, post `@coderabbitai review` alone in a comment.
- Ask again only for behaviour no finding asked for, never for commits that answer threads, fix CI, touch only tests or take the base in.
- `Rate limited` is not a review. `skipped` is not one either, except after a base merge, rebase or retarget, where the earlier review stands.

Its limit is 100 files, counted after the base branch's `.coderabbit.yaml` `path_filters`.

Whoever fixes a finding answers it: the lane it was sent to, or you when you hold the PR as its lane.

- Read every review, thread and comment since your last pass. Outside-diff, nitpick and additional comments sit in the review body with no thread, and CodeRabbit edits its summary comment in place.
- Check each finding against the source. Fix every real one in this PR, by deleting or narrowing where you can; decline the rest with a reason.
- Reply in each thread once its fix is pushed: `@coderabbitai (agent, for the maintainer) Fixed in <sha>: <what>.` A finding with no thread gets one PR comment. Replies are limited to about 25 an hour across every PR.
- The reviewer that opened a thread closes it, never you (`no-thread-resolve` refuses it). Never write "resolve" in a reply: CodeRabbit reads it as a command. A thread left open without an answer gets one nudge; a declined finding it will not concede goes to the operator.

## 4. Merging

A PR merges only when:

- it is not a draft, has a proof line, and every Done-when line is ticked or blocked by name; a fix PR names its root cause and fix level;
- required checks are green;
- it is reviewed, or labelled `coderabbit_skip`, and every finding is fixed or declined;
- every thread is closed by the reviewer that opened it;
- a UI change has a complete "Frontend gate" section (`feature`, `references/frontend-gate.md` §3);
- the organizer cleared this content (`organizer` §4). Taking the base in keeps a clearance; any other change turns `rig/cleared` red.

Who merges:

- Where `auto_merge` is true in `flow.json`, `tick` does, one at a time, at the exact commit it checked. Never arm GitHub's own auto-merge: it stays on after a push.
- Otherwise the organizer does, pinned to the head it cleared: `gh pr merge <n> --<merge_method> --match-head-commit <sha>`; with no `flow.json` the method is `merge`.
- A bot's PR can't be cleared: the organizer reads it and merges it by hand under the same conditions.
- With no organizer, ask the operator once for the whole list, then clear and merge each one they grant.
- Where `rig-meta.sh get <repo> merge_queue` is true, enqueue it instead.

Held:

- A release PR and a screen the operator has not approved are theirs: label the second `needs-operator`.
- A PR that waits for another, such as the second of two migrations, is labelled `blocked` until the first has merged and it has taken the base in.
- Only a `p0` PR merges into a red default branch.

Merged means GitHub says so. Retarget a stacked PR, and delete its base branch, only after that. A body closing several issues repeats the keyword: `closes #a, closes #b`.
