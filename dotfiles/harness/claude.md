# Harness: Claude Code
What Claude Code does not tell an agent itself.

- A subagent with no `effort:` frontmatter runs at the settings default, `high` on this machine, not the parent's level; every agent in the rig plugin names its own.
- On Opus 5.5, Sonnet 5.5 and Fable 5.2, `/effort` keeps the prompt cache. Raise it for one hard step and lower it after.
- Planner seat: Agent `planner` (Opus 5.5, `high`), with `model` set to Fable 5.2 only when the operator allows it. Reuse it with SendMessage inside the prompt-cache hour.
