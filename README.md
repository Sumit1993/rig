# rig

Sumit's portable Claude Code working style: one plugin plus dotfiles. A fresh machine behaves identically in two minutes.

## What's inside

Plugin `rig`, path-independent via `${CLAUDE_PLUGIN_ROOT}`:

| Piece | One line |
|---|---|
| `skills/triage` | Before any issue write: search open and closed, fold or file, Goal / Done when / Pointers, link and close right |
| `skills/compass` | Where the estate stands and what is next: goals are numbered milestones, `p0` orders inside one, the pick is one command |
| `skills/no-doze` | Wait on long work without dozing: sentinel first, evidence-keyed loops, batch scripts over agent-per-step |
| `skills/autopilot` | Hold a long unattended run: the host's hourly fresh-session tick first, session and lanes in their own worktrees, stall rule, green is not evidence, park what needs a human |
| `skills/full-send` | "full send": prove, challenge, file, babysit and merge a PR with nobody watching |
| `skills/full-stop` | "full stop": the full-send work, stopping with the PR ready for the operator to merge |
| `skills/prove-it` | Observed evidence before "done": reproduce first, prove it where the user touches it, never buy green, report each proof |
| `skills/council` | "council": GPT Sol and a fresh Opus judge in parallel rounds, Gemini as an unscored jester; verdicts land in the PR body |
| `skills/babysit-pr` | A PR after it is raised: reviews (CodeRabbit routine, Claude lane, assayer), reading and answering findings, resolving, merging |
| `skills/assayer` | Review rounds through the assayer runner (Codex by default, OpenCode free): admission, template contract, coverage count, runner limits, round budget, findings as review debt |
| `skills/adversary` | The adversary seat challenges ideas, plans, specs, approaches, implementations and decisions; Sol through the host's delegation, a fresh Opus when Sol is unreachable; evidence-backed objections survive rebuttal rounds |
| `skills/codex-desktop` | WSL hands scoped desktop work to the Windows Codex app in threads it starts with no click; Computer Use evidence returns to the judge |
| `skills/why-first` | Doing something new that may have a standard: research why it exists (forces with sources), then what, reception, implications; no reference persona |
| `skills/hill-climb` | Lanes fix a product until judges score every category at the bar: bar from a survey, requirements as data, climb mode, multi-judge checkpoints, distribution pass |
| `skills/rig-skill` | Before writing rig prose: subtract first, where a rule goes, prose over scripts, wiring |
| `skills/docs-drift` | Four-phase docs-drift playbook plus the illustration standard |
| `skills/tweet` | Draft tweet options for @Desolatte from the session, voice and dedup from n8n |
| `skills/no-comments` | Enforce the comment budget on a diff via `agents/comment-sicko`. Vendored from pstack, patched 2026-08-22 |
| `agents/comment-sicko` | The subagent `no-comments` spawns. Deletes comments, never code |
| `agents/planner` | The planner seat: specs and rulings on Opus 5.5 at effort high |
| `agents/fable-planner` | The planner seat on Fable 5.2, used only when the operator allows Fable |
The rig plugin ships only the gates that stop real harm: `no-thread-resolve` and `safe-stash`.

`dotfiles/AGENTS.md` loads on every turn in every project, so it carries routing and rules only. Procedure lives in a skill that loads on demand. It is harness-neutral: it names seats (organizer, planner, adversary, reader) and capabilities, and `dotfiles/harness/{claude,codex,codex-desktop,agy}.md` say how each harness reaches them and which gates it enforces.

Each harness's global instructions are generated from the same two pieces, the core and that harness's overlay. Claude Code reads no user-level `AGENTS.md`, so `install.sh` writes `~/.claude/CLAUDE.md` as an `@` import of `AGENTS.md` and `harness/claude.md` from this checkout; machine-local rules go below the marker line. Codex (`~/.codex/AGENTS.md`), agy (`~/.gemini/AGENTS.md`) and the Windows Codex app get a generated file of core plus overlay. agy also keeps `GEMINI.md`, its lane-worker contract. A plugin cannot carry any of this.

Dotfiles, what a plugin cannot carry: `AGENTS.md`, `harness/*.md`, `harnesses.json`, `settings.fragment.json` (registers this repo as a marketplace and enables the plugin), `GEMINI.md`, `install.sh`, `install-windows.sh`, the `build-*-plugin.sh` builders and `dedupe.sh`.

One source, several harnesses. `dotfiles/harnesses.json` declares what each target gets: `claude` (Claude Code on WSL or native Windows, the whole plugin from the marketplace), `codex` (WSL CLI), `codex-desktop` (the Windows app), `claude-windows` and `agy` (lane-first). Per target it lists skills, hooks, agents, runtime files and the doctrine overlay. The builders read it, and a build fails on an artifact no target names, on a shipped skill that points at a skill the target lacks, and on a missing runtime file. `install.sh --check` reports drift per target, including Codex hooks still waiting for trust in `/hooks`. `dotfiles/tests/test-builders.sh` covers the builders.

## Guard observation

Hooks that block or rewrite tool calls report their firing to `mage observe`. This gives `mage why <id>` a key and records guard activations for learning.

### Guard identifiers

| Hook file | Guard id |
|---|---|
| `plugins/rig/hooks/safe-stash.sh` | `rig/guard/safe-stash` |
| `plugins/rig/hooks/no-thread-resolve.sh` | `rig/guard/no-thread-resolve` |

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

Run `install.sh` from Git Bash, the shell Claude Code on Windows runs hooks in. The `claude` target then installs whole, hooks included. `install-windows.sh` installs the `codex-desktop` target into `~/.codex` only when no `codex` CLI shares it, since the app and the CLI read the same home here. Two Windows binaries need a shim in a PATH directory ahead of them, such as `~/.local/bin`:

- `jq.exe` (`winget install jqlang.jq`) writes CRLF, and `$(jq -r …)` keeps the `\r`. `install.sh` refuses to run until `jq` writes LF. The shim is `~/.local/bin/jq`: `#!/bin/sh` then `exec "<path to jq.exe>" -b "$@"`.
- python.org's installer ships no `python3.exe`, and the `python3` in `WindowsApps` is a Store alias stub. The shim is `~/.local/bin/python3`, the same two lines with `python.exe`, or turn the alias off under App execution aliases.

`.gitattributes` keeps the checkout LF regardless of `core.autocrlf`; on a clone made before it existed, run `git config core.filemode false` to drop the mode-only diffs NTFS reports.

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

Rule of thumb: if upstream ships a plugin, subscribe to it. Vendor a skill only when you patch it, and say so in the table. pstack is the exception: subscribing pulls 44 skills, about 20 of them one-idea `principle-*` files restating `AGENTS.md`, so one skill and one agent are vendored and patched.

Run `plugins/rig/scripts/ai-context-sweep.sh` (`--delete`) to list or prune `~/ai-context` candidates whose issues have closed.


## The adversary seat

Any agent loads `adversary` for adversarial scrutiny of an idea, plan, spec, approach, implementation or disputed decision. The seat looks for the strongest credible counterexample, challenges whether the checks prove the outcome, researches primary sources and withdraws objections disproven by evidence. The planner seat stays the planner/adjudicator. A verdict never grants merge permission.

GPT-6.2 Sol holds the seat at effort `high`, reached through the host's delegation; when Sol is unreachable, a fresh Opus 5.5 delegate holds it under the same contract, never the author's own context. The delegate's task is `review-contract.md` followed by a frozen packet: the proposal and its criteria, or for repository evidence a clean dedicated worktree at full base and head SHAs. It returns one JSON object with a verdict and an objection ledger whose IDs persist across rebuttal rounds (`adversary` §4).

## Windows desktop tasks from WSL

CC or Codex load `rig:codex-desktop` to hand bounded desktop work to the Windows Codex desktop app, whose Computer Use drives the real desktop. On a WSL machine, development, CC, AGY and Rig stay in WSL; either way Windows needs the signed-in app with Computer Use enabled.

```text
packet → handoff.py → codex-lane/tasks/<slug>/ → codex_thread.py new → send → Computer Use
report + window screenshots + MD5s + build identity → CC → fresh adversarial judgment
```

`codex_thread.py` starts a thread through the app's bundled app-server, mounts it with a `codex://threads/<id>` link and queues work with `codex.exe queue`: no human Send, several threads at once. This transport is undocumented and version-pinned (verified on app 26.1002); the skill's §4 lists its limits, the per-app approval prompt and the Claude Code allow rules it needs. All threads share one trusted lane folder, so the app asks for trust once. `handoff.py --open` keeps the documented composer handoff as the fallback.
