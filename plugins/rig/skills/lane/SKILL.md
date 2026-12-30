---
name: lane
description: "Load before designing or implementing changes, including CI and review fixes."
metadata:
  version: "1.0.0"
---

# Lane

## 1. Before code

Recover card decisions, related work and gates. For product or architecture use `feature`. For fixes use `references/issue-work.md`. Helpers share the card. Delegate independent work via `organizer` model guidance and own integration.

Operator tooling needs automated tests for silent work loss, wrong merges or operator blockage. Exercise other changes manually.

## 2. Evidence

Reproduce defects first. Verify each requirement at the user boundary. Never weaken tests for a pass. Name blockers. Only the operator drops requirements.

## 3. CI

Run focused checks during assembly. Serialize heavy local runs. Track expected migration failures through integration and compare with baseline. After two unexpected red rounds follow `references/issue-work.md` §2.

## 4. Delivery

Group related commits that can ship and revert together. Separate blockers, migrations, sensitive changes and independent decisions. Submit the combined branch once ready. Draft when gated. For existing PRs use `pr-watcher` → `references/batching.md`.

Include type, risks, proof and closing issues. For moves and refactors list every path under `## Scope` with `move:`, `paths:`, `edit:`, `new:` or `remove:` and a `because` reason. Run `python3 <skill-dir>/../../scripts/merge-line.py check <n>`. Follow `pr-watcher` through merge or accepted handoff.

Record PR, results, owner, next check and wake event on each card. Reuse watches. Advance independent work while waiting. Recheck decisions and outstanding work on wake.

## 5. Operator

Bring blocking choices with evidence and a recommendation.
