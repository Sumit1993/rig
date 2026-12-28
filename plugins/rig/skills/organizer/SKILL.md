---
name: organizer
description: "Load to coordinate multiple asks, board work, launches, issues, releases or unattended work."
metadata:
  version: "1.0.0"
---

# Organizer

## 1. Ownership

Own order, holds and exceptions. Read board and thread state only unless asked to investigate. The operator owns product and architecture. Lanes own implementation, evidence and questions. The watcher owns PRs.

## 2. Intake

Discuss ideas here or with the existing lane. Record agreed work as an outcome and observable check. Prioritize firsthand faults. Respect operator priority, otherwise append. Apply the first match after running `python3 <skill-dir>/../../scripts/merge-line.py load`:

1. Data loss, security, red default branch or blocked operator overrides limits. Start immediately.
2. Route overlapping files to their owner. Parallel lanes need disjoint files.
3. Launch fixes exempt from ready limits.
4. If told to land first, queue unless explicitly prioritized.
5. Launch within `build_lanes` (default two), otherwise queue.

## 3. Launch

Use `references/launch.md` for briefs, `references/models.md` for every launch or delegate and `references/seats.md` for seats. Verify ownership, model and effort after launch. Start the watcher with the first lane. A lone lane may watch its PR.

## 4. Decisions

Check existing rulings. Keep questions on blocked cards with a recommendation. Stop at green with `needs-operator` for releases, publishing, unapproved visuals, named or exported interfaces, scope changes, rulesets, admin settings and deleting others' work.

## 5. Each wake

Read the live board. Skip holds and blockers including inherited ones. Check remaining In Progress threads by launch `clientRequestId`. Replace or requeue only after the run ends without pending input or open card questions. Launch within capacity and surface forgotten work.

For authorized unattended runs, arm a recurring wake before launch and disarm at handback.

## References

Use `references/board.md` for cards, decisions and weekly handoff, `references/issues.md` before issue writes and `references/release.md` for releases.
