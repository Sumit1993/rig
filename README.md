# rig

Sumit's portable Claude Code working style: one plugin plus dotfiles. A fresh machine behaves identically in two minutes.

## What's inside

Plugin `rig`, path-independent via `${CLAUDE_PLUGIN_ROOT}`:

| Piece | One line |
|---|---|
| `skills/organizer` | Role: keeps the plan and the building in line with the operator's decisions: cards, order, lanes, models; supervising the product stays the operator's |
| `skills/feature` | The door for a new feature or a UI change: define, why, facts and states, ways in, worst cases, playing page, the operator's look, build, real use; one file per step; research and frontend gate in `references/` |
| `skills/lane` | Role: designs or builds one job to a pushed draft PR with proof; issue detail in `references/` |
| `skills/pr-watcher` | Role: takes a finished PR to merged: ready places, clearing, red checks, the merge gate; reviews, merging, gates and batching in `references/` |
| `skills/judge` | Role: the adversary seat tries to break a proposal before it is built; "council" puts several providers on it |
| `skills/hill-climb` | Lanes fix a product until judges score every category at the bar: bar from a survey, requirements as data, climb mode, multi-judge checkpoints, distribution pass |
| `skills/rig-skill` | Before writing rig prose: subtract first, where a rule goes, prose over scripts, wiring |
| `skills/tweet` | Draft tweet options for @Desolatte from the session, voice and dedup from n8n |
| `scripts/drift.py` | Counts from session logs whether threads follow the rules; run at the weekly handoff |
| `agents/planner` | The planner seat: specs and advice on Opus 5.6 at effort medium |
The rig plugin ships only the gates that stop real harm: `no-thread-resolve`, `safe-stash`, `ready-limit` and `dispatch`. `dispatch` refuses a T3 launch or delegate whose model or effort doesn't fit its declared `Task:` in `models.md` (quiet at level `best`), a build lane whose board card is held, blocked, finished or already launched, and a lane's repeated or routine message to its organizer. It reserves each launch in `~/ai-context/state/rig/launches/` and keeps who briefed a session in `state/rig/pings/`. `card-context` gates nothing: for a board card a message names it adds a short assignment from `backlog --json` (status, holds, blockers, open criteria and questions, restrictions and pointers to decisions on it and its parents, the next step), at most 5,000 characters, the own card first. After that only what changed, a reworded decision with its new words; the whole again after a compaction. The thread's card is the first one a brief or a work order hands it, on any message; while it can't be read, that is said once. It reads `plan` in `flow.json`, and keeps only card ids and hashes in `~/ai-context/state/rig/cards/`.

`dotfiles/AGENTS.md` loads on every turn in every project, so it carries routing and rules only. Procedures load on demand. Claude imports the shared file from this checkout through `~/.claude/CLAUDE.md`. Machine-local rules stay below the marker. Codex and agy get generated copies. agy also keeps its `GEMINI.md` work orders.

Dotfiles, what a plugin cannot carry: `AGENTS.md`, `harnesses.json`, `settings.fragment.json` (registers this repo as a marketplace and enables the plugin), `GEMINI.md`, `install.sh`, `install-windows.sh`, `external-skills.json` with `install-external-skills.sh`, the `build-*-plugin.sh` builders and `dedupe.sh`.

One source, several harnesses. `dotfiles/harnesses.json` declares what each target gets: `claude` (Claude Code on WSL or native Windows, the whole plugin from the marketplace), `codex` (WSL CLI), `claude-windows` and `agy` (lane-first). Per target it lists skills, hooks, agents, runtime files and the doctrine overlay. The builders read it, and a build fails on an artifact no target names, on a shipped skill that points at a skill the target lacks, and on a missing runtime file. `install.sh --check` reports drift per target, including Codex hooks still waiting for trust in `/hooks`. `dotfiles/tests/test-builders.sh` covers the builders.

## The merge line

A project opts in with `~/ai-context/<repo>/flow.json`. Only the operator edits it, and a change needs no restart:

```json
{"build_lanes": 0, "ready_prs": 0, "limited_types": ["feat", "refactor", "perf"], "merge_method": "squash", "auto_merge": false, "ignore_checks": "", "review_over": 0, "ordered_paths": [], "plan": "<board folder>"}
```

- `ready-limit` refuses to open or ready one pull request more than `ready_prs`. It counts before the pull request opens, so two lanes at the same moment can still pass together.
- `limited_types` narrows that to pull requests whose title has one of those types, so a `fix:` never waits. Without it every pull request counts; a title without a type always does.
- `plugins/rig/scripts/merge-line.py` keeps the review queue, records what was cleared, and, where `auto_merge` is true, merges a cleared pull request at the exact commit it checked.
- `merge-line.py clear` first compares the pull request with its own account of itself (`check` asks only that): every changed file of a refactor or a move under a line of its `## Scope`, and for new UI a "Frontend gate" whose evidence exists, is current, and comes from a session that loaded the design skills. `--operator-chose "<words>"` clears anyway.
- `merge-line.py tick` runs from the machine's scheduler every 2 minutes, without a model; try it first with `tick --dry-run --repo <owner/name>`.
- From the project checkout, `merge-line.py report` reads the board, Git and GitHub without running the queue. `--json` includes exceptions, shared references, branch tips, staged inputs and dependencies. A branch match suggests a PR, never ownership. A partial report names unavailable sources and exits nonzero.
- Use `branch:name@sha` references to pin handoffs. Optional `--lanes FILE` reads a JSON array of `threadId`, `status` and optional `branch` for linked threads. `--installed SHA` checks commit ancestry against that build and the default branch. Cherry-picked changes need separate verification.
- `merge-line.py load` shows the ready places taken, the drafts waiting for one, the review queue, and whether to land what is waiting before starting more.
- `plan` is the folder of a [Backlog.md](https://github.com/MrLesk/Backlog.md) board (`npm i -g backlog.md`) with the columns To Do, In Progress, In Review and Done. `tick` moves a card that links a pull request: ready is In Review, merged with every check ticked is Done, merged with checks open goes back to In Progress. `load` adds what the board needs from a person, and Done cards whose pull request is still open.
- Above `review_over` changed lines the `coderabbit_skip` label does not count.
- A new numbered entry in an `ordered_paths` folder, such as a migration, must sort after the newest on the base branch, and is always reviewed.
- Nothing holds `build_lanes` but the organizer.
- Without the file, neither limit applies.

### Model level

`best`, `balanced` (the default) or `saving`, one word in `~/ai-context/models`; a project's `flow.json` overrides it with `"models"`. `echo saving > ~/ai-context/models` flips it for the next thread launched. The table is in `plugins/rig/skills/organizer/references/models.md`.

## Guard observation

Hooks that block or rewrite tool calls report their firing to `mage observe`. This gives `mage why <id>` a key and records guard activations for learning.

### Guard identifiers

| Hook file | Guard id |
|---|---|
| `plugins/rig/hooks/safe-stash.sh` | `rig/guard/safe-stash` |
| `plugins/rig/hooks/no-thread-resolve.sh` | `rig/guard/no-thread-resolve` |
| `plugins/rig/hooks/ready-limit.sh` | `rig/guard/ready-limit` |
| `plugins/rig/hooks/dispatch.sh` | `rig/guard/dispatch` |

### Header convention and reporting

Each blocking hook declares its identifier directly below the shebang line:

```bash
# mage:rig/guard/<slug>
```

Before exiting on a block decision, the hook calls the shared reporter:

```bash
report_guard "rig/guard/<slug>" "$tool" "$detail"
```

The reporter library is at `plugins/rig/hooks/lib/report-guard.sh`.

### Fail-open contract

The reporter is fire-and-forget and always fails open. If `mage` or `jq` is absent from PATH, the function returns 0. Calls to `mage observe` run with a 5 second timeout. Any error, non-zero exit, or timeout is ignored so the hook still exits with its block code. The reporter writes nothing to stdout because hook stdout is a protocol channel.

## New machine

```bash
git clone https://github.com/Sumit1993/rig && ./rig/dotfiles/install.sh
```

### Native Windows

Run `install.sh` from Git Bash, the shell Claude Code on Windows runs hooks in. The `claude` target then installs whole, hooks included. Two Windows binaries need a shim in a PATH directory ahead of them, such as `~/.local/bin`:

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

Rule of thumb: if upstream ships a plugin, subscribe to it. Vendor a skill only when you patch it, and say so in the table. pstack is the exception: subscribing pulls 44 skills, about 20 of them one-idea `principle-*` files restating `AGENTS.md`, so one skill and one agent are vendored and patched.

Run `plugins/rig/scripts/ai-context-sweep.sh` (`--delete`) to list or prune `~/ai-context` candidates whose issues have closed.


## The adversary seat

Any agent loads `judge` for adversarial scrutiny of an idea, plan, spec, approach or disputed decision before it is built. The seat looks for the strongest credible counterexample, challenges whether the checks prove the outcome, researches primary sources and withdraws objections disproven by evidence. The planner seat stays the planner/adjudicator. A verdict never grants merge permission.

GPT-6.2 Sol holds the seat at effort `high`, or GPT-6.2 Astra at `medium` for a big change; when neither is reachable, a fresh Opus 5.6 delegate holds it under the same contract, never the author's own context. The delegate's task is `review-contract.md` followed by the proposal. It returns one JSON object with a verdict and an objection ledger whose IDs persist across rebuttal rounds (`judge` §3).
