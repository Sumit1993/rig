---
name: babysit-pr
description: "Use when asked to watch a PR through CI or review, or during an explicitly requested delivery workflow."
license: MIT
metadata:
  upstream: "https://github.com/t3dotgg/tstack/tree/b4260d887cf22bd26617cdf86847138577d46414/skills/babysit-pr"
  upstream_version: "b4260d887cf22bd26617cdf86847138577d46414"
  upstream_latest_seen: "b4260d887cf22bd26617cdf86847138577d46414"
  patched: "true"
  patch_note: "Use native watches, retain repository gates and respect the requested stopping point."
---

# Babysit a PR

Read the user's stopping point, live head, base, outstanding reviews and checks before waiting. A monitoring request alone authorizes reporting. Fix and push only where the task includes that work. Preserve holds and draft intent. Monitoring alone never authorizes merging.

- Investigate failed checks on the current revision. Distinguish flakes from regressions and verify reviewer claims against the code, including older unresolved findings. Prove fixes before pushing. Preserve reviewer ownership of threads. Respect project-specific review requirements and avoid duplicate bot requests.
- In T3, handle existing findings first. Use one `watch_pull_request` per PR and end the turn. On wake, check the new state against the current head. Keep the existing watch while waiting. Use `unwatch_pull_request` before handing back. Elsewhere use the host's native CI or review notifications. If no watcher is available, report what remains pending without claiming future monitoring.
- Before handoff, check the actual base for drift, conflicts or superseded work. Report the PR link, current revision, checks, required reviews and remaining decisions. Return to the caller's delivery instructions for any merge.
