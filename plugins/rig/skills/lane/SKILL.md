---
name: lane
description: "Load before you design a change or write product code: a feature, an issue, a bug, a red check or a review finding, whether a brief launched you or the operator asked."
metadata:
  version: "1.0.0"
---

# Lane

You own one job, from the brief to a pushed draft PR with proof. A lane that designs or builds a feature or a UI change loads `feature`; a wording or bug fix does not. This skill says when to look wider and when you are done.

## 1. Before any code

Start from your card: read it, the decisions, documents and open PRs it links, the other cards in progress, and the project's `LANES.md`. Name what you reuse, change or clash with. When you open a PR, link it on the card at once. Then, for your case:

| You are | Read | Beside you |
| --- | --- | --- |
| designing or building a feature or a UI change, or making a decision others will build on | the `feature` skill, from its next step | readers and researchers; you alone write the code |
| fixing an issue, a bug, a red check or a finding | `references/issue-work.md`, and for a finding `pr-watcher`, `references/reviews.md` | no builder and no tester |

A judge (`judge`, or the planner seat) may be asked in every case. A lane runs beside the session, never in front of it: work you would stop and wait on you do yourself, or a reader does when it is reading (`organizer`, `references/models.md`).

Tests:

- The agent that writes the code never writes or edits its tests while a tester seat is reachable. The tester gets the evidence and the interface, never the diff, and shows each test failing first; a test that needs judgement goes to a Claude model other than the author's.
- With no tester reachable, the author writes its own tests, failing first, rather than stall; issue work always does.
- A repo of the operator's own tooling, rig included, takes almost no tests, whatever a role says: only where a silent failure could lose work, merge the wrong thing or block the operator. Anything else is tried once by hand.

- Check each fact against the code or a primary source, the brief's included.
- A failed read that decides a limit, a filter or a check fails closed, and its test tells an unset value apart from a read error.
- A fix that ends in adopting or replacing something becomes a `feature`; say so.
- On a conflict or a red gate, stop and report. Keep working on what a question does not block.

## 2. Done when

- Every Done-when line is done with real proof, or blocked by something outside the lane, named: a missing token, an operator decision, another issue. "Not proven", "out of scope" or "simulated" is not done.
- Dropping a line is the operator's call.
- Proof is what you watched work in this session, where the user touches it, on a build that holds the change. A green test, a mock or a delegate's word is not proof. For a fix, the failure was reproduced first and the same steps now pass.
- Never edit, skip or weaken a test to pass it.
- Name what you could not prove.

## 3. Local first, CI last

- Before a push that runs CI, run the touched tests and the affected end-to-end shard locally: Windows natively, Linux jobs under act in a WSL distro (rig's `dotfiles/local-ci/wsl-ci.sh`). macOS stays CI-only, and the hosted run stays the PR's proof.
- A red CI leg is reproduced and fixed locally, only that spec, under load. Never push to see whether it passes.
- After a second red round (`references/issue-work.md` §2), every failure it showed gets its reproduction or disposition before the next push.
- Interim pushes carry `[skip ci]`. One heavy local run at a time per machine.
- Start a long run in the background and let its exit wake you. A wait is keyed on evidence with a deadline: never poll with model turns.

## 4. Handover

The lane ends when its branch is pushed and a draft PR is open. The PR body carries the change, its root cause and fix level for a fix, the Done-when ticked with one proof line each, `closes #a, closes #b` with the keyword repeated, and a resume note: the traps and the checks run.

- Give the PR its true title type: `fix:` for a fix, never to get past the ready limit.
- Label it `coderabbit_skip` when it is small, mechanical or routine (`pr-watcher`, `references/reviews.md` says what counts).
- Before you stop, pause or hand over, your card says where the work stands, the one next step, and the branch or PR (`organizer`, `references/board.md`, cards). No handover file. Tick the checks you proved and add a picture of a changed screen.
- Hand the PR to the watcher and stop. One lane, one job: never wait for CI, a review or a merge. A later finding or red check goes to a new lane.
- Write to the organizer only to say what waits for the operator (§5, the operator), a change to what was agreed, or a major blocker neither you nor the watcher can clear.
- A lane with a watcher never merges. With no watcher, or on "full send" from the operator for one small task, you also hold the PR: load `pr-watcher`, mark it ready, clear it and take it on from there.

## 5. The operator

When you need their input or want them to see something, put the question or the pictures in your own thread, complete and with your pick. Ask it on your card too, with your thread's link, and send the organizer that link. The operator answers in your thread, nobody for them; put the answer on the board the same turn. Until then, go on with what isn't blocked.
