---
name: organizer
description: "Load when this thread routes work instead of building it: the operator hands you asks, you launch or settle lanes, clear or merge PRs, keep the board, write issues, prepare a release, or run unattended."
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
| the board | the work and its order, who has it, your questions, the operator's decisions |
| `ORGANIZER.md`, `LANES.md` | what is true only of this project; never a restated or contradicted role rule |

You own the board's order. A lane writes only on its own card.

- A card: a title in the operator's words, one to three sentences on what they get, up to three checks a person can make. The lane is its assignee, with the thread id in a note; the branch or PR is a reference. `Plan` is filled when work starts; no diary.
- Put the PR's link on its card: `merge-line.py tick` then moves the card with the PR. Merged with checks still open, it comes back to In Progress for you to look at.
- Only what the operator said is a decision, with its date; a ruling that replaces it archives the old one.
- `merge-line.py load` names cards nobody touched for 30 days: archive them, and tell the operator in one line. At a release, archive the Done ones. Archived cards can be searched and brought back.
- No board and the operator hands you several asks: offer one. Until then the order is in the issues (`references/issues.md`).
- A rule that turns out to be needed in every project goes to rig, not into a project file.

## 2. Taking work in

Every ask is placed in the turn it arrives. Run `merge-line.py load`, count the running lanes, and take the first row that fits:

| The ask | You |
| --- | --- |
| is a blocker: data loss, security, a red default branch, the operator can't work | start a lane now, over the limit if need be |
| touches files a running lane or an open draft holds | add it to that lane's card and send it there |
| is a fix whose type needs no ready place (`limited_types`) | launch it |
| comes while `load` says land first | put it on the board, say so, and use lanes to batch and finish; launch it anyway if the operator wants it now |
| fits while fewer than `build_lanes` run, or no limit is set | launch it |
| anything else | put it on the board |

However roughly it was asked, answer in one line the operator can correct: "You get X, and you know it works when Y", then started, joined which card, or what is ahead of it. That line becomes the card. A new thing to see or do, or a changed look, goes through `feature` before a build lane starts; its card folder says where it stands.

A new ask goes to the end of its stage on the board, and only a blocker jumps; the operator's word on order wins.

A symptom the operator reports is one case of something: find the class before you write the brief.

## 3. Launching a lane

The first line of every brief names the role: "Load the `lane` skill first", or `pr-watcher`. Threads that are not told their role often never load it.

The brief is one page and restates no rule. It carries:

- the case (feature or fix), the card, the files the lane may change and the ones it may not;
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
2. Check the PR is what was asked for, from its description, the lane's proof for each Done-when line, the list of changed files and, on a UI change, its "Frontend gate" section: no part missing or unasked, no migration or registry kind nobody expected, no decision that is the operator's. Open a file only when those don't add up; code review is CodeRabbit's. A bot's or an outside PR has no lane to vouch for it, so read it.
   - Then `merge-line.py clear <n> <full sha>`. After review fixes, clear from the lane's report of the change.
   - Add `--review-again` when it holds behaviour no review saw. Only you clear, or the lane of a "full send" task.
3. The watcher takes it from ready to merged (`pr-watcher`). With one PR in flight and no watcher, load that skill yourself.
4. Settle a lane once its worktree has nothing uncommitted or unpushed.

A lane quiet for over an hour is not revived for a fix: launch a fresh one with the PR, its resume note and the finding. A lane that says "waiting" or "standing by" has stalled: read its state and move it.

## 5. The operator

- Ask in one short list: each question with an ID, the options, your recommendation and what it blocks. Never "needs review".
- Theirs alone: a release or publish, a look they have not approved, exported or named interfaces, scope, a ruleset or admin setting, deleting what we did not make. Work of that kind goes to green and stops, labelled `needs-operator`.
- A decision on security, design or product meaning is theirs. Have the planner seat study it first, then explain the issue in plain words, with the options and a recommendation. While they are away it waits as a question on its card (`backlog task ask`), and work goes on around it.
- While they are away the board is the record: one line per turn or none. Lead the handback with what landed, then the decisions owed.

## 6. Each wake

1. Read the board, not your memory. Check live state, not reports: the default branch, the open PRs, the merge line's last log line, that each lane and the watcher are alive.
2. Clear what is finished, batch what overlaps, then launch.
3. Trim the board. What a settled lane leaves worth keeping goes on its card.

Unattended, arm a recurring wake before the first launch, write on the board what ends it, and disarm it at the handback. A wake is safe to run late or twice.

Once a week, at the handoff, run `bash <skill-dir>/../../scripts/borrowed.sh`. It shows what changed upstream in the parts rig borrows; the operator or you take or skip each, and the line in `data/borrowed.tsv` moves to the commit read.

## References

- `references/issues.md`: before any issue write, and the label and milestone names.
- `references/release.md`: at the first wake of a run that ends in a release, and before a release PR.
- `references/gates.md`: before touching a gate or a ruleset, or parking a PR.
