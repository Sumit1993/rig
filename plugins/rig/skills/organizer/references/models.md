# Which model does the job

Read the level at every launch: `"models"` in the project's `flow.json`, else the word in `~/ai-context/models`, else `balanced`. Only the operator changes either (`echo saving > ~/ai-context/models`). A change takes effect on the next thread launched; running threads keep their model.

| The job | `best` | `balanced` | `saving` |
| --- | --- | --- | --- |
| review comments, a red check, merging main, a small or well-described fix, a build from a settled design | Opus 5.6 | Sonnet 5.6 | Sonnet 5.6 |
| the watcher, a scheduled or hourly check | Opus 5.6 `low` | Sonnet 5.6 | Sonnet 5.6 |
| reading one thing, a lookup, a search | Sonnet 5.6 | Haiku 5.5 or GPT-6 Luna | Haiku 5.5 or GPT-6 Luna |
| designing or building a new screen, or a hard bug | Opus 5.6 | Opus 5.6 | Sonnet 5.6; Opus only after it failed |
| anything else | `seats.md` | `seats.md` | `seats.md`, its cheaper fit first |

- Effort is `medium` unless the cell says otherwise; `high` only for a reason the brief states (a stall at medium). Lower effort before downgrading a model. A coordinator that only routes work runs at `low`. Only the operator changes a seat's effort.
- Name the model and the effort on every launch and delegate.
- Below `best`, a brief for Opus carries a line `Opus because: <reason>`; `model-reason` refuses the launch without it.
- Code goes to Claude. GPT models read, relate, research and review.
- A seat or a row is a recommendation: work never stalls on one. A model the route cannot reach is reported, and the work goes on with the nearest tier named in the report.
- Reach a model with whatever delegation the harness offers, never by launching another harness's CLI.
- Sub-par output is redone one tier up unasked.
- Ask a delegate for evidence: "mark anything you couldn't confirm, and say where you looked". Every model below Opus needs explicit verification steps.
