---
name: council
description: "Use only when the user explicitly requests a council or multi-model critique."
license: MIT
metadata:
  upstream: "https://github.com/t3dotgg/tstack/tree/b4260d887cf22bd26617cdf86847138577d46414/skills/council"
  upstream_version: "b4260d887cf22bd26617cdf86847138577d46414"
  upstream_latest_seen: "b4260d887cf22bd26617cdf86847138577d46414"
  patched: "true"
  patch_note: "Independent read-only reviews with a bounded synthesis and no scoring or publication."
---

# Council

Identify the proposal or diff, the user's constraints and the decision at stake. Freeze the same revision or proposal for everyone.

Run one parallel round with three independent reviewers from distinct providers when available. Honor named models and host delegation rules. If a requested provider is unavailable, disclose the gap before substituting. If fewer than two independent models are available, report the limitation. Share only necessary material within authorized boundaries.

Give each reviewer the same brief without other reviewers' opinions. Ask for the strongest realistic failure, supporting evidence, a way to disprove it and the smallest remedy. Require read-only work with no subdelegation, edits or external posts.

Verify claims against source or direct tests. Consolidate duplicates and explain significant disagreement. Report the recommendation, material objections, evidence and remaining uncertainty in chat. Do not assign scores, chase consensus, edit PR descriptions or treat the verdict as merge permission.
