---
name: modernize
description: "Use when asked to modernize or rebase a stale PR against its current base."
license: MIT
metadata:
  upstream: "https://github.com/t3dotgg/tstack/tree/b4260d887cf22bd26617cdf86847138577d46414/skills/modernize"
  upstream_version: "b4260d887cf22bd26617cdf86847138577d46414"
  upstream_latest_seen: "b4260d887cf22bd26617cdf86847138577d46414"
  patched: "true"
  patch_note: "Check for superseded work and limit branch updates to the requested scope."
---

# Modernize

Fetch the PR head and intended base. Record the original remote head SHA. Use an isolated worktree if the current checkout has edits or is in use. Read the goal, review feedback and diff. Check new base commits and related PRs for changed APIs, moved ownership, removed features or a solution that already shipped.

Choose a disposition before publishing.

- **Modernize** if the original approach still fits. Rebase onto the fetched base, resolve conflicts in favor of the intended behavior and current invariants, compare the old and new series with `git range-diff`, inspect the final diff and run focused checks. When authorized to update the PR, push only its head branch with an explicit lease against the recorded remote SHA. Stop if the head moved.
- **Rework** if the goal survives but the design no longer fits. Explain the smallest necessary rewrite and proceed only within the authorized scope.
- **Superseded** if newer work covers the goal. Show the evidence. Leave the PR untouched.

Give the disposition, PR link, evidence, verification and any remaining decision. Do not close, retarget, merge or post comments as part of a rebase.
