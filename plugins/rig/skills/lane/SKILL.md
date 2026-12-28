---
name: lane
description: "Load before designing or implementing one change, including CI and review fixes."
metadata:
  version: "1.0.0"
---

# Lane

## 1. Before any code

Read the full card, decisions, links, active cards, open PRs and `LANES.md`. Verify the brief. Failed reads for limits, filters or checks fail closed.

- Feature or UI: load `feature`. For architecture, adoption or replacement use `feature` steps 1–2. Check standards against running systems. Own the design through acceptance. Record owner, decision, tradeoffs, tests and next action even without a PR.
- Fixes: `references/issue-work.md`. Findings also need `pr-watcher` → `references/reviews.md`.
- Write implementation yourself. Use `organizer` → `references/models.md` for parallel research, judges and tests. Start with failing tests. An independent agent writes feature tests from the interface alone.
- Operator tooling needs automated tests only for silent work loss, wrong merges or operator blockage. Exercise everything else manually.

## 2. Evidence

Reproduce bugs first. Observe each acceptance check yourself at the user boundary. Name external blockers. Only the operator drops requirements. Never weaken or skip tests to pass.

## 3. CI

Run affected tests and end-to-end shards locally before CI. Use `dotfiles/local-ci/wsl-ci.sh` for Linux. macOS stays CI-only. One heavy background run at once. Interim pushes use `[skip ci]`. Reproduce failures locally. After two red rounds apply `references/issue-work.md` §2.

## 4. Handover

Push a draft with accurate type, change, risks, proof per requirement and `closes #a, closes #b`. Use `coderabbit_skip` only as allowed by `pr-watcher` → `references/reviews.md`. For refactors and moves list every file under `## Scope` using `move:`, `paths:` or `edit:`, `new:`, `remove:` entries with `because` and reason. Split unrelated work.

Pass `python3 <skill-dir>/../../scripts/merge-line.py check <n>` here. Update the card with PR, checks, UI pictures and next step. Hand off PR follow-through only. Without a watcher or on explicit small-task “full send”, load `pr-watcher`.

Notify the organizer once per `Plan change, <matter>:` or unresolved cross-lane `Blocker, <matter>:`.

## 5. The operator

Check existing decisions before presenting evidence and your recommendation.
