# Which model does the job

Read the level at every launch: `"models"` in the project's `flow.json`, else the word in `~/ai-context/models`, else `balanced`. Only the operator changes either (`echo saving > ~/ai-context/models`). A change takes effect on the next thread launched; running threads keep their model.

| Task | The job | `best` | `balanced` | `saving` |
| --- | --- | --- | --- | --- |
| `fix` | review comments, a red check, merging main, a small or well-described fix | Opus 5.6 | Sonnet 5.6; Opus 5.6 | Sonnet 5.6; Opus 5.6 |
| `build` | a build from a settled design | Opus 5.6 | Sonnet 5.6; Opus 5.6 | Sonnet 5.6; Opus 5.6 |
| `design` | designing or building a new screen | Opus 5.6 | Opus 5.6 | Sonnet 5.6; Opus 5.6 only after it failed |
| `hard-bug` | a hard bug | Opus 5.6 | Opus 5.6 | Sonnet 5.6; Opus 5.6 only after it failed |
| `watch` | the watcher, a scheduled or hourly check | Opus 5.6 `low` | Sonnet 5.6 | Sonnet 5.6 |
| `coordinate` | an organizer that only routes work | Opus 5.6 `low` | Opus 5.6 `low` | Opus 5.6 `low` |
| `lookup` | reading one thing, a lookup, a search | Sonnet 5.6 | Haiku 5.5 or GPT-6 Luna | Haiku 5.5 or GPT-6 Luna |
| `research` | relating many items, research, verification | `seats.md` | Sonnet 5.6, GPT-6.2 Sol or GPT-6.1 Terra; Opus 5.6 | GPT-6.1 Terra, Sonnet 5.6 or GPT-6.2 Sol |
| `review` | a judge, an adversary, a design review | `seats.md` | GPT-6.2 Sol `high`, GPT-6.2 Astra or Sonnet 5.6; Opus 5.6 | GPT-6.2 Sol `high`, GPT-6.2 Astra or Sonnet 5.6; Opus 5.6 |
| `plan` | the planner seat | `seats.md` | Opus 5.6 or GPT-6.2 Astra | GPT-6.2 Astra; Opus 5.6 |
| `deterministic` | counting, listing, renaming, a fixed script | no agent: run it | no agent: run it | no agent: run it |

- Every launch and delegate names model and effort, and its brief says `Task: <kind>`; `pr-watcher`, `organizer` and `judge` briefs have theirs. Below `best`, the `dispatch` hook refuses what this table doesn't allow and says which line is missing.
- A cell's first model is the pick. Effort is `medium` unless the cell says otherwise. Lower it before the model. Above it: `High because: <reason>`, never for `lookup`, `watch` or `coordinate`. Opus: `Opus because: <reason>`.
- The operator's own pick: `Operator chose: <model>, <their words>`, never on your own account.
- Models out of reach: `Fallback because: <which one and why>` with the nearest tier. Work never stalls on a model.
- Code goes to Claude. Reach a model with the harness's own delegation, never another harness's CLI.
- Redo sub-par output one tier up, unasked. Ask for evidence: "mark anything you couldn't confirm, and say where you looked".
