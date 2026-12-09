---
name: work
description: "Load before starting a feature or working an issue, and before writing a lane's brief: research once, re-explore before patching, the scale bar, the Done-when, local first, the frontend gate."
metadata:
  version: "1.0.0"
---

# Work

Agents default to patching the instance in front of them. That is how a codebase fills with slop. This skill decides when to research, when to stop patching and look for a better way, and what every choice is judged against. Read the reference for your case, not all three.

## 1. Which case

| You are | Read | Delegation |
| --- | --- | --- |
| Starting a feature, a new surface, or a decision others will build on | `references/feature-start.md` | Readers and researchers may run beside you; you alone write the code |
| Fixing an issue, a bug, a red check or a review finding | `references/issue-work.md` | Solo: no subagents and no tester seat; write your own tests, each failing first |
| Choosing a library, a design or a quality bar in any case | `references/scale-and-standards.md` | As the case above |

A lane brief names the case, and the lane reads that reference before any code. In every case, a failed read that decides a limit, a filter or a check fails closed, never to the permissive answer, and its test tells an unset value apart from a read error. Judging seats (the adversary, the planner) are open to every case; they judge, they do not build. A fix whose re-explore check ends in adopting or replacing becomes the feature case, and the lane's report says so.

## 2. Done when

A lane hands back only when every Done-when line is done with real proof (`prove-it`), or blocked by something outside the lane, named with its blocker: a missing token, an operator decision, another issue. "Not proven", "out of scope" or "simulated" on a line the brief asked for is not done. Dropping a line is the operator's call, never the lane's or the organizer's. The brief copies the Done-when from the operator's ask, one numbered line per part, nothing reworded away; the organizer checks the PR against it before review and before merge.

## 3. Local first, CI last

CI is the final proof, never the loop.

- Before any push that runs CI, run the touched unit and integration tests and the affected end-to-end shard locally: Windows natively, Linux CI jobs under act in a dedicated WSL distro (rig's `dotfiles/local-ci/wsl-ci.sh` builds and cleans it), from a clone on the distro's own filesystem. macOS stays CI-only.
- A red CI leg is reproduced locally first, only that spec, repeated under load, and fixed there; `diagnosing-bugs` builds that loop where it is installed. Never push to see whether it passes.
- A PR's second red round, counted as `references/issue-work.md` §2 says, fires the re-explore check: every failure that round showed gets its reproduction or disposition before the next push, never one failure per push.
- act reproduces; it does not prove. It ignores concurrency, timeouts and OIDC, so the hosted run stays the PR's proof.
- Interim pushes carry `[skip ci]`; one full CI run at the end, waited on in the background.
- Heavy local end-to-end runs go one lane at a time per machine. On settle, prune stopped containers and delete the lane's clone.

## 4. The frontend gate

A change to a frontend, before its PR leaves draft, follows `references/frontend-gate.md`: it loads the skills its rows route to, applies `references/slip-proofing.md` to every screen, then gets an Opus `high` design review on screenshots and a Sol `high` UX adversary pass. The PR body lists every skill loaded with its finding or "none", and each verdict with the model that gave it; a missing line fails the gate.
