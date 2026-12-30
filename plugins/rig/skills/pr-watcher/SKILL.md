---
name: pr-watcher
description: "Load to own finished PRs through red checks, conflicts, review findings, clearance and merge."
metadata:
  version: "1.0.0"
---

# PR watcher

Unless also the lane, never code or read lane transcripts. Run `merge-line.py` via `python3 <skill-dir>/../../scripts/merge-line.py`.

## 1. Each wake

Act only on assigned PRs. Promote completed, unblocked drafts in board order as places free up. Apply `ready_prs` only to `limited_types` when configured. Exempt drafts can go ready immediately. A blocker can displace another PR to draft.

- Merged or closed: reconcile outstanding checks with the owner. Resume newly unblocked work or return it to its owner.
- Red, conflicting or disputed: inspect evidence. Separate infrastructure and cancellation from code faults. Send real faults to the active lane or launch a replacement with PR and evidence (`organizer` → `references/launch.md`).
- Missing or red `rig/cleared`: apply §2.
- Dependency merged: remove `blocked` and update the branch.
- Red default branch: request a fix lane unless a `p0` PR exists.
- Green but open: run `merge-line.py why <n>`.

Watch only owned PRs until handoff. For decisions follow `lane` §5.

## 2. Ready to merge

Require current clearance, ready status, green required checks, proof or named blockers per requirement, root cause and level for fixes, review or `coderabbit_skip` outside `Sumit1993/rig`, and UI evidence per `feature` → `references/frontend-gate.md` §3. Address every finding. Every thread must be closed by its reviewer.

Check scope, migrations, registries and operator decisions against the description, proof and files. Inspect code when evidence conflicts or lacks lane verification. Only the watcher or self-watching lane clears with `merge-line.py clear <n> <full sha>`. Inspect totals. Reserve `--operator-chose` for quoted approval and `--review-again` for unreviewed behaviour. Only base updates preserve clearance.

## References

Read `references/reviews.md` for review decisions, `references/merging.md` before merging or holding, `references/gates.md` for gates or parking and `references/batching.md` for stacks or combining PRs.
