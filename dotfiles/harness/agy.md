# Harness: Antigravity CLI (agy)
agy is mostly a lane, not an organizer. A lane run follows `GEMINI.md`, the lane-worker contract: do exactly the work order, verify once, report raw output. What follows applies when the operator talks to agy directly.

- Spawn a subagent: `invoke_subagent`; agents take `model: inherit|flash|pro` and no effort.
- Ask the operator: end the turn with the question.
- Wait in the background: a command that went to the background wakes the session when it ends; never poll it with `manage_task` or `schedule` a check.
- Wake-up: none; agy does not hold an unattended run.
- Worktrees: `git -c core.longpaths=true worktree add --no-track <path> -b <branch> origin/<default>`, then copy the gitignored files `.worktreeinclude` names, worked by absolute path.
- Seats: agy's own subagents are Gemini only, so the planner, adversary and reader seats are reported unreachable here.
- Gates: none. agy's hooks take a different payload and rig ships none to it, so every rule in `AGENTS.md` is self-enforced here.
