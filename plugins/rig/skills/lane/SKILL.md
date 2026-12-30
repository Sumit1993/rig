---
name: lane
description: "Load before designing or implementing changes, including CI and review fixes."
metadata:
  version: "1.0.0"
---

# Lane

## 1. Before any code

Read the full card, decisions, links, active cards, open PRs and `LANES.md`. Verify the brief. Failed reads for limits, filters or checks fail closed.

- Feature or UI: load `feature`. For architecture, adoption or replacement use `feature` steps 1–2. Check standards against running systems. Own the design through acceptance. Record owner, decision, tradeoffs, tests and next action even without a PR.
- Fixes: `references/issue-work.md`. Findings also need `pr-watcher` → `references/reviews.md`.
- Work solo by default. Own implementation, integration and dependencies. Delegate separable work to save time or seek a fresh review to reduce risk. Respect the operator's model and cost choices. Subagents share your card. See `organizer` → `references/models.md`. Start with failing tests.
- Operator tooling needs automated tests only for silent work loss, wrong merges or operator blockage. Exercise everything else manually.

## 2. Evidence

Reproduce bugs first. Observe each acceptance check yourself at the user boundary. Name external blockers. Only the operator drops requirements. Never weaken or skip tests to pass.

## 3. CI

During an approved migration, use focused checks while intermediate steps are deliberately incomplete. Track expected failures through integration. Compare the combined result with the baseline and pass required checks before merge.

Run focused checks while building. Push the combined change for CI and review when ready. Keep heavy local runs serial. Reproduce unexpected failures locally. After two unexpected red rounds apply `references/issue-work.md` §2.

## 4. Delivery

Keep related fixes in separate commits on one branch when they can be reviewed and reverted together. Split unrelated work, blockers, migrations, security-sensitive changes and independent product decisions.

Open one PR when the batch is ready. Use a draft if a gate or ready limit requires it. Include accurate type, change, risks, proof per requirement and `closes #a, closes #b`. Use `coderabbit_skip` only as allowed by `pr-watcher` → `references/reviews.md`. For refactors and moves list every file under `## Scope` using `move:`, `paths:` or `edit:`, `new:`, `remove:` entries with `because` and reason.

Pass `python3 <skill-dir>/../../scripts/merge-line.py check <n>` here. Update each card with PR, checks, UI pictures and next step. Use `pr-watcher` yourself through merge unless another owner accepts the PR.

Keep progress on the card. Ask the organizer only about blockers the owners cannot resolve together.

## 5. The operator

Present the decision with evidence and a recommendation as soon as it blocks delivery.
