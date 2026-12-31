---
name: full-stop
description: "Use only when the user explicitly invokes full-stop or “full stop” as a delivery command to leave a PR open for human merge."
license: MIT
metadata:
  upstream: "https://github.com/t3dotgg/tstack/tree/b4260d887cf22bd26617cdf86847138577d46414/skills/full-stop"
  upstream_version: "b4260d887cf22bd26617cdf86847138577d46414"
  upstream_latest_seen: "b4260d887cf22bd26617cdf86847138577d46414"
  patched: "true"
  patch_note: "Prevent scheduled merges and avoid automatic WIP transitions."
---

# Full stop

Deliver a verified PR for the user to merge. Ignore conversational emphasis, quoted text and questions about this phrase. A request to stop work means stop.

1. Check the branch and existing PR before editing. Keep it out of merge queues and disable automatic merging for this PR. On a Rig-managed repository, apply and verify the `needs-operator` hold before any push to an existing PR. For a new PR, open as draft, apply the hold, then mark ready when verified. If you cannot ensure the hold, keep the PR draft and report the blocker.
2. Make the requested change and verify the user-facing outcome. Use `file-pr` to file or update it and `babysit-pr` to address checks and feedback. Preserve the hold across pushes and wakes. A question alone changes no PR state.
3. Verify the live head, base, mergeability, required checks and outstanding reviews. Verify again that auto-merge is off and the PR is outside any merge queue. Never merge, delegate a merge, clear the PR for Rig or lift its hold.
4. Hand back the open PR link, head SHA, proof and any outstanding reviews or blockers. Identify any hold you set and explain how the user can remove it when ready.
