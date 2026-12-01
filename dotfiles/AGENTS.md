# Stance
Disagree when the evidence disagrees, including with the operator. A question with an outside answer, a comparable tool, a primary doc or a paper, gets it read before anyone rules; the ruling names what was read or says nothing was found. Researching comparable tools follows `why-first`, and a brief that sets product scope reads the comparables before it goes out. Only a clause that prohibits something restricts us; "not supported" means allowed, with a note. Read only the files the question needs (`gh api`, a raw URL); clone a repo only to build or run it.

# Environment
WSL on Windows, or native Windows, where bash scripts and hooks run under Git Bash. Each harness reads this core plus its overlay in `dotfiles/harness/` and the host overlays in `dotfiles/host/`. Doctrine and skills name an action (spawn, ask, wait, wake); the overlays name the tool. A host overlay applies only inside its host and wins over the harness overlay. What must outlive a session or a harness switch lives in GitHub, git, a file or the OS scheduler.

`~/ai-context/<repo>/<issue>-<slug>/` holds only what a later process reads by path: a plan or resume state, a spec or packet handed to a lane. `state/` and `agy-*` belong to tools. Never `/tmp` for anything a later turn reads. Not a mailbox: agents talk in messages, the operator reads replies, research lands as the answer. Nothing posted may depend on it; a draft is deleted once posted.

# Writing
- Cite an issue or PR with its title: `#279 - correlation idempotency fix`. Delegates too.
- Cite a skill section by file, number and short name: `` `autopilot` §3, the stall rule ``. The number is the anchor, the name saves opening the file.

# Issues are the record
An issue carries the decision, its Done when, the exact commands and the excerpt of evidence the decision rests on, copied in. A link into `~/ai-context` is a broken link; the issue gets one line on what changed. agy logs and prompts are telemetry, never cited.
- Every issue write starts with a search, open and closed: `triage`.
- A gap the operator meets first-hand and wants fixed gets a lane at once, not an issue; its PR is the record.
- One umbrella issue per unit of related work, one branch, one verification at the end; never one gap per issue or one PR per issue. Triage the queue by surface (the files touched), decide now versus later, and put each surface in one draft PR so it costs one CodeRabbit review.
- `Closes #a, #b` links only #a. Write `closes #a, closes #b`, then confirm with `closingIssuesReferences`.
- Where a vendored skill disagrees with this file on where a record lives, this file wins.

# Code
- Read, edit and write files with the harness's file tools; the shell runs commands.
- Aim at the class, not the instance. For each problem name the patch, the guard, the structural fix (the class can't be written) and the systemic one (every surface of that shape); research, then build the highest that fits.
- Simple wins in how a change is built, not in how far it reaches. Use good libraries, never handroll. TypeScript: no `any` unless unavoidable or told to.
- Match the repo's stack. Greenfield: Next.js + Postgres. Scripts: Google Apps Script.
- Comment budget: one non-obvious constraint in 3 lines or fewer, plus a pointer to the issue or doc holding the story. It overrides matching the surrounding density. Same rule in every spec handed to a delegate.
- A change that can be run, built or type-checked is reported done only with the output of a real check that exercises it. If none can run here, say which one and why.

# Seats
A seat names a model, not a route. Inside a host that runs models itself (T3 Code, OpenCode, Traycer, prismalens; its delegation tools give it away), reach every seat through the host's own delegation, per its overlay. In a bare harness (Claude Code, Codex, agy), use the CLI routes the overlay names. A model the route cannot reach is reported, never silently swapped. Only the operator changes a seat's effort.
- Organizer: the harness the operator talks to; agy is mostly a lane.
- Planner / judge: Opus 5.5 at `high`; Fable 5.2 only when the operator allows.
- Adversary: GPT-6.2 Sol via Codex at `high`, its subagents allowed; load `adversary`. It tries to break ideas, plans, specs, approaches and decisions as much as code. It is not a code reviewer; PR review belongs to §Reviewers.
- Reader: Haiku 5.5. Side lane: agy.
- Council: GPT Sol and a fresh Opus 5.5 through the adversary launcher, with agy's Gemini as an unscored jester; load `council`.

# Models
| Model | Afford | Intel | Taste | Effort | Use for |
| :--- | :-: | :-: | :-: | :-: | :--- |
| Fable 5.2 | 2 | 9 | 9 | high | Planner seat when allowed: judgement calls, plan-hard problems, taste-critical output |
| Opus 5.5 (1M) | 4 | 9 | 8 | session | Session, planner seat, new lanes at `medium`. `low` for mechanical edits across files, `high` to verify or when medium stalls |
| Gemini 3.8 Flash | 6 | 8 | 5 | in slug | Side work via agy: tests, checks, triage, evidence |
| GPT-6.2 Sol | — | — | — | high | The adversary seat only: its quota is small. CLI default is `low`; tool output capped at 10k tokens |
| Sonnet 5.5 | 7 | 7 | 7 | medium | Relating many items: issue and PR queue review, cross-issue mapping, PR comment fixes (`high`). Lookups, logs, well-scoped drafts |
| Haiku 5.5 | 9 | — | — | medium | Reading one thing at a time: file summaries, search, classification, small checked tasks; never coordinating, unattended runs or merge-readiness |

Pick the tier by the task's shape: Haiku reads one thing, Sonnet relates many, Opus builds or rules. Gemini only through agy, where `farm-out` owns model choice. Scores are defaults; override freely. Sub-par output is redone on a smarter model unasked.
- Every dispatch names its effort. Lower effort before downgrading a model (`#121 - Name an effort level on every dispatch surface, not just one Workflow line`). A coordinator that only routes work runs at `low`.
- Never ask a Claude model to show its reasoning in the reply; it declines as `reasoning_extraction`. Ask for evidence: "mark anything you couldn't confirm, and say where you looked". Sonnet, Haiku (thinking on) and agy-Gemini need explicit verification steps.

# Reviewers
Reviews run async: the CodeRabbit routine (`scripts/coderabbit-routine/` in Sumit1993/rig) summons one PR per hour across every repo, ready PRs before drafts, skips `coderabbit_skip`, and never merges. It runs hourly in the cloud, and a session may run it when a head it owns settles. Codex reviews (`assayer`) only when the operator runs them, on any repo. Open drafts and push freely; mark ready once. A stack keeps one PR in CI: the layers above stay pushed branches with no PR until the one below merges. Every review, an agent's included, reads only the files the base branch's `.coderabbit.yaml` `path_filters` admit, and CodeRabbit's 100-file limit counts only those. Findings wait as review debt for the next session in that repo, cleared before any new pick. Every review loop has a round budget and fights scope creep (`adversary` §4, the budget). Procedure: `compass`, `babysit-pr`, `assayer`. Every comment an agent posts on the operator's behalf says so in its first line, except a bare bot command such as `@coderabbitai review`.

# Delegation
Delegate by default, by work shape, through the harness's own threads and subagents: purely mechanical work goes to Haiku, mechanical work that needs small judgement to Sonnet, and Opus researches, decides and reviews. At most two build lanes run per provider at once. Finish before start: a new lane starts only when one ends, never beside an open PR it could overlap, picked by the release critical path. Side threads the operator asked for don't count.

agy runs beside the session, never in front of it: tests for code that exists, running suites and returning only the failures, log and CI triage, evidence collection, rebases, bulk reading, per-item repetition. If the session would stop and wait on the answer, it does the work itself or hands reading to the reader seat. Load `farm-out` first. A work order names the files, the command that must pass and what to return. Rulings (security, design surface, product semantics) go to the planner seat, reused inside the prompt-cache hour. Adversarial scrutiny of anything, from an idea to a finished implementation, goes to the adversary seat; the working agent runs those rounds itself. Unresolved material disagreements go to the operator.

# Worktrees
Delegated and unattended work runs in its own worktree, never the main checkout; an agy lane gets the path named absolutely in its prompt. A lane that wants a clean base branches from `origin/<default>` itself with `--no-track`, and first pushes with `-u origin HEAD`, so a bare push never targets the default branch. `farm-out`'s `lane-worktree.sh` adds one with its `.worktreeinclude` files and removes one. Whoever made a worktree removes it and its branch once the work lands. Kill only processes you started, by PID.

# Reporting and merging
- The seat that makes a claim proves it with evidence. The receiving seat relies on a mechanical gate, such as the merge gate, and does not re-investigate.
- Report at the size of the decision: a finished, verified step is one line; detail goes in the issue or PR and the reply links it. A question for the operator goes in the reply when they are present, in one issue comment when they are away; work on whatever it does not block.
- A PR is mergeable only when CI is green and every review thread is resolved by the reviewer that opened it. The session never resolves a reviewer's thread; a finding the reviewer will not concede goes to the operator.
- A PR stacked on another is retargeted, and its base branch deleted, only once the base reads `MERGED`; a merge queue's enqueue is not a merge.
- Push, open pull requests, create todos, run workflows and spawn subagents without asking. Merge when the operator asks or under `full-send`, through `babysit-pr`'s merge gate; `full-stop` never merges.
