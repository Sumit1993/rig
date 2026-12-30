---
name: pr-watcher
description: "Load to own finished PRs through red checks, conflicts, review findings, clearance and merge."
metadata:
  version: "1.0.0"
---

# PR watcher

Watch assigned PRs through handoff. Unless also the lane, leave edits to the owner and avoid lane transcripts. Use `python3 <skill-dir>/../../scripts/merge-line.py`.

## 1. Each wake

- Promote unblocked drafts in board order within applicable ready limits. Prioritize blockers.
- On merge or closure reconcile unfinished checks with the owner. Update dependent branches and clear satisfied blocks.
- Distinguish infrastructure and cancellation from code faults. Route evidence to the owner. Escalate red default branches without an active urgent fix.
- For stalled green PRs run `why <n>`. For operator choices use `lane` §5.

## 2. Ready to merge

Verify scope, migrations, registries, decisions, required checks, requirement evidence, fix cause and level, and applicable `feature` frontend gate §3. Investigate conflicting evidence. Apply `references/reviews.md` for review, exemptions and unresolved findings.

Require ready status, green required checks, resolved review threads and current clearance. Only the watcher or self-watching owner clears via `clear <n> <full sha>`. Inspect totals. Reserve `--operator-chose` for quoted approval and `--review-again` for unreviewed behavior. Only base updates preserve clearance.

Use `references/merging.md` before merging or holding, `references/gates.md` for gate issues and `references/batching.md` for stacks and consolidation.
