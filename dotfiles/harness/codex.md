# Harness: Codex CLI (WSL)
How Codex does what `AGENTS.md` names. Codex holds the adversary seat; it organizes only when the operator runs it directly.

- Spawn a subagent: ask for one in plain words ("spawn an agent to…"), or define one in `~/.codex/agents/<name>.toml` with `model` and `model_reasoning_effort`.
- Ask the operator: end the turn with the question.
- Wait in the background: start the job detached with its output to a file and a sentinel on exit, then check the sentinel (`no-doze`).
- Wake-up: none; a run that must outlive the session is held inside a host.
- Worktrees: `git worktree add --no-track <path> -b <branch> origin/<default>`, then copy the gitignored files `.worktreeinclude` names. Work in them by absolute path.
- Seats: other seats are reached only through a host's delegation; outside one, report them unreachable.
- Gates: the rig hooks the Codex build ships (`dotfiles/harnesses.json`), and only once trusted in `/hooks`; every rebuild needs the trust again. A rule whose hook is not shipped here is self-enforced.
- Quota: `/status` in the TUI.
