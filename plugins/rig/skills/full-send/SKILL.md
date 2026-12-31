---
name: full-send
description: "Use only when the user explicitly invokes full-send or “full send” to deliver through merge."
license: MIT
metadata:
  upstream: "https://github.com/t3dotgg/tstack/tree/b4260d887cf22bd26617cdf86847138577d46414/skills/full-send"
  upstream_version: "b4260d887cf22bd26617cdf86847138577d46414"
  upstream_latest_seen: "b4260d887cf22bd26617cdf86847138577d46414"
  patched: "true"
  patch_note: "Require deliberate invocation and honor repository merge gates."
---

# Full send

Confirm the requested change and destination. A mention, quote or question about this command grants no permission. The instruction covers merging only the requested PR.

1. Check existing work and the intended base. Work on a feature branch, preserve unrelated edits and implement the smallest complete fix. Reproduce the issue, test the affected behavior and inspect the final diff.
2. Use `file-pr` to create or update the PR. Use `babysit-pr` through CI and review. Carry the merge instruction across wakes. Recheck after each push.
3. Verify the current head, base, required checks, review decisions, unresolved threads, conflicts and project holds. Honor human review and repository policy. Stop for unresolved decisions or failed verification. Never override protections, invent clearance or remove someone else's hold.
4. Where Rig manages landing, check `python3 <skill-dir>/../../scripts/merge-line.py why <pr>`. After verifying the current diff and all other prerequisites, use `clear <pr> <full-head-sha>` only if authorized to clear it. Let the configured scheduler land it. Else use the repository's normal merge method or required queue, pinned to the verified head.
5. Confirm GitHub shows the PR merged. Report the link, merge commit, verification and decisions. If blocked, give the specific blocker and the next decision. A queued PR is still pending.
