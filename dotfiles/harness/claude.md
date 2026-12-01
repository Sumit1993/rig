# Harness: Claude Code
How Claude Code does what `AGENTS.md` names.

- Spawn a subagent: the Agent tool with `subagent_type` and `model`; in a Workflow, `agent()` with `model` and `effort`. A subagent with no `effort:` frontmatter runs at the settings default, `high` on this machine, not the parent's level; every agent in the rig plugin names its own.
- Effort: on Opus 5.5, Sonnet 5.5 and Fable 5.2, `/effort` keeps the prompt cache. Raise it for one hard step and lower it after.
- Ask the operator: AskUserQuestion.
- Wait in the background: Bash `run_in_background`, Monitor; `no-doze` holds the rules.
- Wake-up: a run that must outlive the session is held inside a host (`autopilot` §0); `CronCreate` only for ticks while this session stays open.
- Worktrees: `EnterWorktree` for this session, `isolation: "worktree"` for a subagent.
- Planner seat: Agent `planner` (Opus 5.5, `high`); `fable-planner` only when the operator allows Fable. Reuse it with SendMessage inside the prompt-cache hour.
- Adversary seat: outside a host, a fresh Agent on Opus 5.5 at `high` holds it, given `adversary`'s contract and packet; report that GPT Sol was unreachable.
- Reader seat: Agent with `model: haiku`.
- Gates: the rig plugin's hooks. `safe-stash` refuses a bare or unnamed `git stash` and `stash pop`, and `no-thread-resolve` refuses a GraphQL thread resolve.
