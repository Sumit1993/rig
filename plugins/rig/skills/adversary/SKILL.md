---
name: adversary
description: "Load before anyone tries to break a proposal: a second opinion, adversarial challenge, hole-poking or rebuttal of objections on an idea, plan, spec, approach, implementation or decision, and before calling substantial work done."
metadata:
  version: "3.0.0"
---

# Adversary seat

## 1. The seat

The adversary is a role: it tries to break a proposal before anyone acts on it. It is not the implementer, the planner or a merge authority. Invoke it to attack an idea's value or feasibility, a spec's assumptions, competing approaches, a substantial plan before implementation, an implementation before it is called done, or a disputed product or architecture decision.

GPT-6.2 Sol holds it at effort `high`, reached through the host's delegation (the host overlay names how). It may use its own subagents for reading; it owns and verifies every objection they feed it. When Sol cannot be reached, a fresh Opus 5.5 delegate at `high` holds it under the same contract, and the record says who judged. The seat never passes to the author's own context; a self-review is not a substitute.

The agent doing the work runs its own adversary rounds: it starts the delegate and reads the result.

## 2. Frozen packet

The packet carries:

- The mode (idea, plan, spec, approach, code or decision), the original objective and observable acceptance criteria.
- For repository evidence: absolute source paths, the full base and head SHAs, and a clean, dedicated worktree that is not the main checkout. Commit a snapshot first when the work is uncommitted.
- Applicable constraints, linked issues and PRs by title, and the surrounding direction. Private product questions stay in their private record.
- Verification commands and existing evidence, with commands actually run kept apart from proposed checks.
- A bounded question and the evidence that would falsify the recommendation. A first-round packet leaves out the author's defense and preferred verdict.

A proposal without a repository is self-contained: the proposal itself, its assumptions, intended users, alternatives, constraints and success and failure criteria, with source excerpts and exact URLs copied in. A linked mutable document is not frozen evidence.

## 3. Running a round

The delegate's task is `review-contract.md` from this skill's directory, verbatim, followed by the packet. It runs read-only in the frozen worktree, or with no checkout for a standalone proposal. Wait for its result the way the host overlay says.

A result is a failure, never a clean verdict, when:

- the frozen target changed during the run (its head no longer matches the packet's SHA);
- the holder read nothing, or reported an error or a refusal;
- a `survived` verdict names no sources.

## 4. Objections and rebuttals

Findings are confirmed defects, credible risks or open questions. Each objection carries a stable ID, a failure scenario, the violated constraint, evidence, impact and a falsification check. There is no finding count, no speculative certainty and no style-only objection.

The working agent checks each claim and records it accepted, refuted with evidence, or unresolved. It fixes accepted findings and starts a fresh delegate with the previous result, the revised target and its evidence-based response to each objection. The new result keeps every prior ID: open, fixed or withdrawn. Fixed is kept apart from merely disputed. The seat tests rebuttals rather than accepting or defending its earlier answer.

The budget: one round plus a rebuttal on the changed target. Stop when no material objection is open; one still open after the rebuttal goes to the operator.

## 5. Evidence and record

Check the target identity and each cited source before relying on a finding. Copy the decision, commands and deciding evidence into the issue, PR or private record; a delegate's transcript is telemetry, never cited.

Unreachable sources are a stated coverage gap, never an invented citation.

## 6. Live evidence

Use `codex-desktop` to run a scoped Windows task or experiment. Feed its test report, screenshots, build identity and missing coverage into a new packet.
