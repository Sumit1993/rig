# Working an issue: the fix levels and the re-explore check

## 1. Root cause and the four levels

Before code, the PR body states the root cause and the four levels: the patch, the guard, the structural fix (the class can't be written) and the systemic one (every surface of that shape). It names the level picked, why, and what that choice costs later. The organizer merges no fix PR whose body lacks this, even on green CI.

## 2. The re-explore check

Before patching, ask whether a better way exists: a library, a tool, or a replacement for the code in question. The check fires when any of these holds:

1. **Repeat failure.** This surface or class failed before, this is its third fix, or the PR's CI went red a second time. Findings that keep returning on the same thing get the class fix in the first round.
2. **Workaround core.** The fix comes down to a timeout, retry, sleep, skip or allowlist. It also gets a second opinion on the approach before the build (the adversary seat, or the planner seat when the adversary is out).
3. **Slow loop.** CI, or any slow outside system, is the feedback loop. Research the tooling that brings the loop local before the next attempt.
4. **Handwritten generic code.** The code being patched solves a problem a maintained library already solves.
5. **Changed premise.** A recorded decision's premise no longer holds: a dropped compatibility promise, a new scale, a retired dependency. Its `Revisit when` fires (`feature-start.md`).
6. **Patching costs more.** The patch costs more than adopting the better option.

A red round is one PR head on which a gating job failed (the required checks, or every job its CI runs when none are required), counting a failure seen before a cancel; reruns on that head are the same round, and the organizer counts them. Before the next push that runs CI, the PR records each failed job's link and its local reproduction or disposition, naming failures the base shows too and checks only hosted CI can prove.

When one fires, run `why-first.md` on the surface and record the result like a feature decision (`feature-start.md` §2). When none fires, fix it and move on; the check is not research on every bug.

## 3. Rules that hold on every fix

- No quarantine, ever: a failing or flaky test gets its root cause fixed, and a rerun to green is not a pass.
- Enumerate the negative paths: failure, empty, timeout, revoked, removed upstream, deprecated. A sync with an outside list handles removals, not only additions. Each path gets a test.
- A dependency bump that breaks something moves forward: lift the cap and fix what breaks; never hold the dependency at the old version.
