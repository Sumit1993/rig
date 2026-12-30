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

Record agreed work as an outcome and observable check. Follow operator priorities, then firsthand faults. Start urgent data loss, security, red default branch or blocked operator work immediately.

Run `python3 <skill-dir>/../../scripts/merge-line.py load`. Check running owners against `build_lanes` when set. Keep coupled work together. Prefer finishing existing deliveries. While one waits on an external dependency, reuse available owners for the next independent approved priority.

## 3. Launch

Use `references/launch.md` for briefs, `references/models.md` for every launch or delegate and `references/seats.md` for seats. Verify ownership, model and effort after launch.

## 4. Decisions

Check prior decisions. For unresolved decisions, ask early and mark the PR `needs-operator`. This covers releases, publishing, unapproved visuals, named or exported interfaces, scope changes, rulesets, admin settings and deleting others' work.

## 5. Exceptions

Check for unpublished work, green PRs awaiting action and idle owners with approved work remaining. Inspect affected threads and resume the owner with the next step. Respect inherited holds and open questions. Confirm a run ended before replacing it.

Before unattended work, ask about foreseeable decisions that could block delivery. Arm the authorized schedule and disarm it at handback.

## References

Use `references/board.md` for cards, decisions and weekly handoff, `references/issues.md` before issue writes and `references/release.md` for releases.
