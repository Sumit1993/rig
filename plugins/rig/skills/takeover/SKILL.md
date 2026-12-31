---
name: takeover
description: "Use when explicitly asked to take over another agent’s thread, branch or PR."
license: MIT
metadata:
  upstream: "https://github.com/t3dotgg/tstack/tree/b4260d887cf22bd26617cdf86847138577d46414/skills/takeover"
  upstream_version: "b4260d887cf22bd26617cdf86847138577d46414"
  upstream_latest_seen: "b4260d887cf22bd26617cdf86847138577d46414"
  patched: "true"
  patch_note: "Preserve scope and authorship without automatically publishing or merging inherited work."
---

# Takeover

Read the source thread or PR, the original goal, subsequent corrections, unresolved reviews and relevant decisions. Compare the handoff with the actual branch, remote head and uncommitted work. Check whether the previous owner is still active before making overlapping edits.

Follow the requested continuation strategy. Keep an existing PR in place when appropriate. For a replacement, carry the original commits onto a separate branch, then commit your fixes separately. Preserve authors, co-author trailers and verified contributor credit through squash merges. Link the original work. Never overwrite another contributor's changes or close their PR without authorization.

If the base has moved, consult `modernize` before updating the branch. Reproduce the original problem and verify the inherited solution independently. Check for concurrent updates before publication. Use `file-pr` or `babysit-pr` only for requested handoff steps.

Summarize what you inherited, what you changed, how you verified it, contributor credit and remaining decisions.
