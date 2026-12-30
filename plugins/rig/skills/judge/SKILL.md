---
name: judge
description: "Load before anyone tries to break an idea, plan, spec, approach or decision ahead of building it: a second opinion, a challenge, a rebuttal of objections, or when the operator says \"council\"."
metadata:
  version: "1.0.0"
---

# Judge

Challenge proposals and running flows. Leave PR code review to CodeRabbit.

## 1. Who

Use a fresh GPT-6.2 Sol at high or GPT-6.2 Astra at medium for major changes. If both are unavailable use a fresh Opus 5.6 at medium and disclose the substitution. For an explicit council use `references/council.md`.

## 2. Round

Send `review-contract.md` verbatim followed by the proposal. Reject empty research, errors, refusals and unsupported verdicts.

## 3. Objections

Verify each objection. Fix accepted problems, refute with evidence or mark unresolved. Stop when material objections clear. Otherwise allow one fresh rebuttal with prior results, changes and responses. Escalate remaining material disputes. Record decisions and primary evidence, never delegate transcripts.
