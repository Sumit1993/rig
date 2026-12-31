# rig

Sumit's portable Claude Code working style: one plugin plus dotfiles. A fresh machine behaves identically in two minutes.

## What's inside

Plugin `rig`, path-independent via `${CLAUDE_PLUGIN_ROOT}`:

| Piece | One line |
|---|---|
| `skills/full-send` | Explicit delivery request through verified merge |
| `skills/full-stop` | Explicit delivery request ending with an open PR for human merge |
| `skills/file-pr` | File or update a PR with evidence |
| `skills/babysit-pr` | Watch checks and address authorized feedback |
| `skills/modernize` | Reassess stale work before rebasing |
| `skills/takeover` | Continue inherited work and preserve contributor credit |
| `skills/catch-up` | Give a read-only briefing |
| `skills/council` | Request one round of independent critiques |
| `sol-loop` (external) | Run a bounded implementation review with a second model |
| `skills/backlog` | Finds the project board and selects a guide from the installed Backlog.md CLI on demand |
| `skills/feature` | Product and interface design references |
| `skills/hill-climb` | Product comparisons |
| `skills/tweet` | Draft tweet options for @Desolatte from the session, voice and dedup from n8n |

The nine workflows above come from [Theo Browne?s tstack](https://github.com/t3dotgg/tstack/tree/b4260d887cf22bd26617cdf86847138577d46414/skills). Eight are independent Rig adaptations with upstream revisions and changes in their frontmatter. The [MIT notice](plugins/rig/data/tstack-LICENSE) ships with the plugin. The external installer pins `sol-loop` unchanged for Claude and Codex. Review both the manifest pin and the adapted skills when updating.

Invoke `full-send` or `full-stop` deliberately. On repositories using Rig's scheduler, `full-stop` holds the PR with `needs-operator` for the user. A status question, critique or handoff alone never authorizes merging.

Board work uses the `backlog` skill and the Backlog.md CLI (`npm install -g backlog.md`, tested with 2.0.6). Prompts, resumes and compactions do not inject cards or track assignments. Include the task ID in handoffs.

`dotfiles/AGENTS.md` is intentionally empty so reinstalling clears old global rules. Claude imports it and Codex and agy get generated copies.

Dotfiles, what a plugin cannot carry: `AGENTS.md`, `harnesses.json`, `settings.fragment.json` (registers this repo as a marketplace and enables the plugin), `GEMINI.md`, `install.sh`, `install-windows.sh`, `external-skills.json` with `install-external-skills.sh`, the `build-*-plugin.sh` builders and `dedupe.sh`.

One source, several harnesses. `dotfiles/harnesses.json` declares what each target gets: `claude` (Claude Code on WSL or native Windows, the whole plugin from the marketplace), `codex` (WSL CLI), `claude-windows` and `agy`. Per target it lists skills, agents, runtime files and the doctrine overlay. The builders read it, and a build fails on an artifact no target names, on a shipped skill that points at a skill the target lacks, and on a missing runtime file. `install.sh --check` reports drift per target, including stale hook registrations. `dotfiles/tests/test-builders.sh` covers the builders.

## The merge line

A project opts in with `~/ai-context/<repo>/flow.json`. Only the operator edits it, and a change needs no restart:

```json
{"build_lanes": 0, "ready_prs": 0, "limited_types": ["feat", "refactor", "perf"], "merge_method": "squash", "auto_merge": false, "ignore_checks": "", "ordered_paths": [], "plan": "<board folder>"}
```

- CodeRabbit starts reviews. Each `merge-line.py tick` can request one missing review after an hour, retry an unanswered request once, or retry after a rate limit expires. Use `--review-again` to request a fresh review and `coderabbit_skip` for exemptions. Run one scheduler per repo.
- With `auto_merge` enabled, Rig merges a cleared PR at the exact commit it checked.
- `merge-line.py clear` first compares the pull request with its own account of itself (`check` asks only that): every changed file of a refactor or a move under a line of its `## Scope`, and for new UI a "Frontend gate" whose evidence exists and matches the current change. `--operator-chose "<words>"` clears anyway.
- `merge-line.py tick` runs from the machine's scheduler every 2 minutes, without a model; try it first with `tick --dry-run --repo <owner/name>`.
- From the project checkout, `merge-line.py report` reads the board, Git and GitHub without making changes. `--json` includes recovery candidates for unfinished work with ended runs or missing assignees, exceptions, shared references, branch tips, staged inputs and dependencies. A branch match suggests a PR, never ownership. A partial report names unavailable sources and exits nonzero.
- Use `branch:name@sha` references to pin handoffs. Optional `--lanes FILE` reads a JSON array of `threadId`, `status` and optional `branch` for linked threads. `--installed SHA` checks commit ancestry against that build and the default branch. Cherry-picked changes need separate verification.
- `merge-line.py load` reports ready places, draft hold labels, PRs awaiting review and the configured build limit separately. Drafts consume no ready places.
- `plan` is the folder of a [Backlog.md](https://github.com/MrLesk/Backlog.md) board (`npm i -g backlog.md`) with the columns To Do, In Progress, In Review and Done. `tick` moves a card that links a pull request: ready is In Review, merged with every check ticked is Done, merged with checks open goes back to In Progress. `load` adds what the board needs from a person, and Done cards whose pull request is still open.
- Use `coderabbit_skip` for mechanical changes regardless of line count. An explicit re-review still requires a review.
- A new numbered entry in an `ordered_paths` folder, such as a migration, must sort after the newest on the base branch, and is always reviewed.
- `ready_prs` and `build_lanes` are planning figures for `merge-line.py load`. Rig does not block opening a PR or marking it ready. `limited_types` filters the reported count by title prefix. Untyped titles always count.

## New machine

```bash
git clone https://github.com/Sumit1993/rig && ./rig/dotfiles/install.sh
```

### Native Windows

Run `install.sh` from Git Bash. Two Windows binaries need a shim in a PATH directory ahead of them, such as `~/.local/bin`:

- `jq.exe` (`winget install jqlang.jq`) writes CRLF, and `$(jq -r …)` keeps the `\r`. `install.sh` refuses to run until `jq` writes LF. The shim is `~/.local/bin/jq`: `#!/bin/sh` then `exec "<path to jq.exe>" -b "$@"`.
- python.org's installer ships no `python3.exe`, and the `python3` in `WindowsApps` is a Store alias stub. The shim is `~/.local/bin/python3`, the same two lines with `python.exe`, or turn the alias off under App execution aliases.

`.gitattributes` keeps the checkout LF regardless of `core.autocrlf`; on a clone made before it existed, run `git config core.filemode false` to drop the mode-only diffs NTFS reports.

### Local CI distro

`dotfiles/local-ci/wsl-ci.sh setup` builds a WSL distro that runs Linux CI jobs under act (Ubuntu 24.04, user `lane`, Node 24, pnpm through corepack, docker CLI, act pinned and checksum-verified); running it again reprovisions in place. `clean <lane>` deletes a lane's clone and prunes stopped containers; `teardown --yes` unregisters the distro. `--distro` or `RIG_CI_DISTRO` names it, `RIG_CI_LANES_DIR` the clone folder. Docker comes from Rancher Desktop: enable the distro under Preferences > WSL > Integrations.

## Vendored skills and their updates

Skills sourced from someone else live here as real copies, never symlinks. A symlink puts the file under another tool's ownership, and `coderabbit skills` and `npx skills` both replace what they manage, dropping any patch.

Every vendored `SKILL.md` records `upstream` in `metadata`, and a patched one also records `upstream_version`, `upstream_latest_seen`, `patched` and `patch_note`. Checking for updates is manual:

```bash
npx skills                 # the pstack-sourced skills
```

When upstream has moved, re-apply the patch onto the new copy rather than diffing two blobs.

## Editing

This repo is the source of truth. Edit here, commit, push; machines with `autoUpdate: true` pick it up. Never edit the loose `~/.claude/skills/` or `~/.agents/skills/` copies; `dedupe.sh` removes them after first plugin load.

Not vendored: `mattpocock/skills`, subscribed as `mattpocock-skills@mattpocock` through `settings.fragment.json`, because a copy installed via `npx skills add` rots silently and a plugin cannot drift. mage and context-mode own their own lifecycles. Tokens and auth never live here.

Third-party skills used unpatched are listed in `dotfiles/external-skills.json`: repo, pinned commit, and the skill's folder in that repo. `install.sh` copies each one into `~/.claude/skills` (Claude Code) and `~/.agents/skills` (Codex, OpenCode, Gemini CLI). It refuses a copy that fails the skill guard (frontmatter name differs from the folder, an unrendered `{{placeholder}}`, a path SKILL.md names that is missing), and moves any folder it replaces to `~/.local/share/rig/external-backups/` instead of deleting it. `install.sh --check` reports a listed skill missing or off its pin, and warns on any other broken skill in either folder. To add or bump a skill, edit its entry and re-run `install.sh`; `npx skills add` no longer installs anything here. Skills that change often and ship as a plugin, like `mattpocock-skills`, stay plugins.

For a family of related external skills, use one entry under `groups` in the same manifest. [Home design](dotfiles/groups/home-design.md) routes floor plans, interiors and walkthroughs to 13 guides. The installer places the router at `<group>/SKILL.md` and each pinned member at `<group>/references/<member>/guide.md` with its supporting files. Only the router appears in the skill list.

To add a group, create `dotfiles/groups/<group>.md` with matching frontmatter and link each guide by task. Give each member a repo, commit and folder path, or use `SKILL.md` for a self-contained file at the repository root. Keep member names out of the standalone list and move any previous standalone copies outside discovery after verifying the group. Run `bash dotfiles/install-external-skills.sh` and then repeat with `--check`. Group checks cover the router, pins and file contents. A failed build leaves the installed group intact.

To retire a group or roll back to an older installer, move both group folders out of discovery first. For example, move `~/.agents/skills/home-design` and `~/.claude/skills/home-design` into separate backup folders outside the skill roots. Remove the manifest entry and router together or revert the change. Check both roots directly. An unlisted group is unmanaged and can still be discovered even if `--check` passes.

If an install is interrupted, confirm no installer is running before removing a stale `.rig-lock-<name>` directory in the affected root. Check `.rig-stage.*/old` for a displaced managed copy and `~/.local/share/rig/external-backups/` for a displaced personal copy. Restore a missing destination before retrying.


Run `plugins/rig/scripts/ai-context-sweep.sh` (`--delete`) to list or prune `~/ai-context` candidates whose issues have closed.
