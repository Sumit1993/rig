---
name: backlog
description: "Use for Backlog.md tasks, board status and handoffs."
---

# Backlog.md

Use the board in `plan` from `$AI_CONTEXT_ROOT/<repo>/flow.json` (default root `~/ai-context`, repo from Git origin). Run Backlog commands in that folder, or in the project's initialized board if no plan is set.

Read the assigned task with `backlog task view <id> --plain` when starting or resuming work. Check parent holds. Recheck blockers before delivery.

For workflow help run `backlog agent-instructions <guide>` with the relevant guide only. Choose `overview`, `task-creation`, `task-execution`, `task-finalization` or `records`.

Do not create or read decision files (`backlog decision`), even where a Backlog.md guide suggests it. A ruling about what the product does goes into the project's own docs as a statement of behaviour; a ruling about a piece of work goes on its card as an acceptance criterion.
