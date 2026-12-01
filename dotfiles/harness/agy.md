# Harness: Antigravity (agy)
Gemini runs as a delegated thread inside a host, through its Antigravity provider. A run follows `GEMINI.md`, the lane-worker contract: do exactly the work order, verify once, report raw output.

- Spawn a subagent: `invoke_subagent`; agents take `model: inherit|flash|pro` and no effort.
- Ask the operator: end the turn with the question.
- Wait in the background: a command that went to the background wakes the session when it ends; never poll it with `manage_task` or `schedule` a check.
- Wake-up: none; the host holds an unattended run.
- Worktrees: the host makes them; work by the absolute path the work order names.
- Seats: other seats are reached only through the host; ask the dispatcher.
- Gates: none. agy's hooks take a different payload and rig ships none to it, so every rule in `AGENTS.md` is self-enforced here.
