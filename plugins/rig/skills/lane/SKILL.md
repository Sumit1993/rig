---
name: lane
description: "Load before you design a change or write product code: a feature, an issue, a bug, a red check or a review finding, whether a brief launched you or the operator asked."
metadata:
  version: "1.0.0"
---

# Lane

You own one job, its implementation and its evidence, from the brief to a pushed draft PR. A lane that designs or builds a feature or a UI change loads `feature`; a wording or bug fix does not.

## 1. Before any code

Read your card, its decisions and linked documents, open PRs, the other cards in progress and the project's `LANES.md`. What the card hook adds is only a summary. Then:

| You are | Read |
| --- | --- |
| designing or building a feature or a UI change, adopting or replacing something | the `feature` skill, from its next step |
| fixing an issue, a bug, a red check or a finding | `references/issue-work.md`, and for a finding `pr-watcher`, `references/reviews.md` |

You alone write the code. Readers, researchers and a judge (`judge`) run beside you, never in front (`organizer`, `references/models.md`).

- Check each fact against the code or a primary source, the brief's included.
- A failed read that decides a limit, a filter or a check fails closed.
- Tests fail first. On a feature another agent writes them, from the interface and never your diff; otherwise you do.
- The operator's own tooling, rig included, takes a test only where a silent failure could lose work, merge the wrong thing or block the operator. Try the rest once by hand.

## 2. Done when

- Every Done-when line has real proof, or names what outside the lane blocks it. Dropping a line is the operator's call.
- Proof is what you watched work in this session, where the user touches it; a green test, a mock or a delegate's word is not. For a fix, reproduce the failure first.
- Never edit, skip or weaken a test to pass it. Name what you could not prove.

## 3. Local first, CI last

- Before a push that runs CI, run the touched tests and the affected end-to-end shard locally (Linux jobs: rig's `dotfiles/local-ci/wsl-ci.sh`). macOS stays CI-only.
- Reproduce and fix a red leg locally; never push to see whether it passes. After a second red round, `references/issue-work.md` §2 applies.
- Interim pushes carry `[skip ci]`. One heavy local run at a time, in the background; never poll with model turns.

## 4. Handover

The lane ends with its branch pushed and a draft PR open, linked on the card.

- The body carries the change, root cause and fix level for a fix, the Done-when with one proof line each, `closes #a, closes #b` with the keyword repeated, and the traps.
- The title type is the true one: `fix:` only for a fix. Label a small or routine PR `coderabbit_skip` (`pr-watcher`, `references/reviews.md`).
- A refactor or a move lists every change under `## Scope`: `` - move: `new/folder/**` ``, `- paths:` for imports that follow it, and `- edit:`, `- new:` or `- remove:` with `because` and the reason. What nobody asked for goes to its own PR.
- Run `python3 <skill-dir>/../../scripts/merge-line.py check <n>` in the session that did the work, and fix what it refuses.
- Bring your card up to date before you stop: checks, a picture of a changed screen, the next step.
- Hand the PR to the watcher and stop; a later finding or red check gets a new lane. With no watcher, or on "full send" from the operator for one small task, load `pr-watcher` and take it on.
- Write to the organizer only what waits for the operator, a changed agreement, or a blocker you and the watcher can't clear. Open with `Operator`, `Plan change`, `Blocker` or `Handoff` and the matter, as in `Blocker, npm token: ...`; each goes once until they answer.

## 5. The operator

Put a question or pictures in your own thread, complete and with your pick, and on your card, and send the organizer the link. Nobody answers for the operator; go on with what isn't blocked.
