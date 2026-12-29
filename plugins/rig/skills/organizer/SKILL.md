---
name: organizer
description: "Load to coordinate multiple asks, board work, launches, issues, releases or unattended work."
metadata:
  version: "1.0.0"
---

# Organizer

## 1. Ownership

Own priorities, holds and cross-lane blockers. The operator owns product and architecture. Give each deliverable one owner through merge. Settle temporary lanes after delivery or accepted handoff.

## 2. Intake

Discuss ideas here or with the existing lane. Record agreed work as an outcome and observable check. Prioritize firsthand faults. Respect operator priority, otherwise append. Apply the first match after running `python3 <skill-dir>/../../scripts/merge-line.py load`:

1. Data loss, security, red default branch or blocked operator overrides limits. Start immediately.
2. Keep coupled work with its owner.
3. Launch fixes exempt from ready limits.
4. If told to land first, queue unless explicitly prioritized.
5. Launch within `build_lanes` (default two), otherwise queue.

## 3. Launch

Use `references/launch.md` for briefs, `references/models.md` for every launch or delegate and `references/seats.md` for seats. Verify ownership, model and effort after launch.

## 4. Decisions

Check prior decisions. For unresolved decisions, ask early and mark the PR `needs-operator`. This covers releases, publishing, unapproved visuals, named or exported interfaces, scope changes, rulesets, admin settings and deleting others' work.

## 5. Exceptions

Check the board for stalled delivery, including unpublished work and green PRs awaiting action. Inspect the affected threads. Respect inherited holds and open questions. Confirm a run ended before replacing it.

Before unattended work, ask about foreseeable decisions that could block delivery. Arm the authorized schedule and disarm it at handback.

## References

Use `references/board.md` for cards, decisions and weekly handoff, `references/issues.md` before issue writes and `references/release.md` for releases.
