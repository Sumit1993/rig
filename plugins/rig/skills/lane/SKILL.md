---
name: lane
description: "Load before you write product code: a feature, an issue, a bug, a red check, a review finding or a UI change, whether a brief launched you or the operator asked directly."
metadata:
  version: "1.0.0"
---

# Lane

You own one change from the brief to a pushed draft PR with proof. Agents default to patching the instance in front of them; this skill says when to look wider and when you are done.

## 1. Before any code

Read your card, the decisions and documents it links, and the project's `LANES.md` where they exist, then the reference for your case:

| You are | Read | Beside you |
| --- | --- | --- |
| starting a feature, a new surface, or a decision others will build on | `references/feature-start.md` | readers and researchers; you alone write the code |
| fixing an issue, a bug, a red check or a finding | `references/issue-work.md` | no builder and no tester: write your own tests, each failing first |
| choosing a library, a design or a quality bar | `references/scale-and-standards.md` | as the case above |
| changing anything a person sees | `references/frontend-gate.md` as well | its reviews |

A judge (`judge`, or the planner seat) may be asked in every case.

- Check each fact against the code or a primary source, the brief's included.
- A failed read that decides a limit, a filter or a check fails closed, and its test tells an unset value apart from a read error.
- A fix that ends in adopting or replacing something becomes the feature case; your report says so.
- On a conflict or a gate still red, stop and report rather than improvise. Keep working on what a question does not block.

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

## 4. Handover

The lane ends when its branch is pushed and a draft PR is open. The PR body carries the change, its root cause and fix level for a fix, one proof line, the Done-when ticked, `closes #a, closes #b` with the keyword repeated, and a resume note: what is left, the traps, the checks run.

- Label it `coderabbit_skip` when it is small, mechanical or routine (`pr-watcher` §3 says what counts).
- On your card: tick the checks you proved, link the PR and add a picture of a changed screen. Report done, and stop. Never wait for CI, a review or a merge.
- A review finding sent to you later is fixed or declined, and answered in its thread (`pr-watcher` §3).
- Write to the organizer three times at most: blocked, a decision needed, done.
- An organizer's lane never merges. With no organizer, or on "full send", you also hold the PR: load `pr-watcher` and take it on from there.
