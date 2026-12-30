---
name: lane
description: "Load before designing or implementing changes, including CI and review fixes."
metadata:
  version: "1.0.0"
---

# Lane

## 1. Before any code

Check the assignment against the card, decisions and related branches or PRs. Verify limits and gates before the actions they govern.

- Feature or UI: load `feature`. For architecture, adoption or replacement use `feature` steps 1–2. Check standards against running systems. Own the design through acceptance. Record owner, decision, tradeoffs, tests and next action even without a PR.
- Fixes: `references/issue-work.md`. Findings also need `pr-watcher` → `references/reviews.md`.
- Delegate independent pieces when worthwhile. Keep integration and proof with the owner. Helpers share the card. Follow `organizer` → `references/models.md`.
- Operator tooling needs automated tests only for silent work loss, wrong merges or operator blockage. Exercise everything else manually.

## 2. Evidence

Reproduce bugs first. Observe each acceptance check yourself at the user boundary. Name external blockers. Only the operator drops requirements. Never weaken or skip tests to pass.

## 3. CI

During approved migrations track expected failures and verify the integrated result against baseline. Required merge checks still apply.

Run focused checks while building. Push the combined change for CI and review when ready. Keep heavy local runs serial. Reproduce unexpected failures locally. After two unexpected red rounds apply `references/issue-work.md` §2.

## 4. Delivery

Keep related fixes in separate commits on one branch when they can be reviewed and reverted together. Split unrelated work, blockers, migrations, security-sensitive changes and independent product decisions.

Open one PR when the batch is ready. Use a draft if a gate or ready limit requires it. Include accurate type, change, risks, proof per requirement and `closes #a, closes #b`. Use `coderabbit_skip` only as allowed by `pr-watcher` → `references/reviews.md`. For refactors and moves list every file under `## Scope` using `move:`, `paths:` or `edit:`, `new:`, `remove:` entries with `because` and reason.

Pass `python3 <skill-dir>/../../scripts/merge-line.py check <n>` here. Update each card with PR, checks, UI pictures and next step. Use `pr-watcher` yourself through merge unless another owner accepts the PR.

Record the owner, remaining check and wake event on the card. Reuse existing watches. Advance independent work during waits. On wake check decisions, branch and outstanding work.

## 5. The operator

Present the decision with evidence and a recommendation as soon as it blocks delivery.
