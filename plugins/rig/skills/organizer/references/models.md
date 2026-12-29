# Which model does the job

Read the level at every launch: `"models"` in the project's `flow.json`, else the word in `~/ai-context/models`, else `balanced`. Only the operator changes either (`echo saving > ~/ai-context/models`). A change takes effect on the next thread launched; running threads keep their model.

| Task | The job | `best` | `balanced` | `saving` |
| --- | --- | --- | --- | --- |
| `fix` | review comments, a red check, merging main, a small or well-described fix | Opus 5.6 | Sonnet 5.6; Opus 5.6 | Sonnet 5.6; Opus 5.6 |
| `build` | routine implementation, Opus for bounded complex refactors | Opus 5.6 | Sonnet 5.6; Opus 5.6 | Sonnet 5.6; Opus 5.6 |
| `design` | designing or building a new screen | Opus 5.6 | Opus 5.6 | Sonnet 5.6; Opus 5.6 only after it failed |
| `hard-bug` | a hard bug | Opus 5.6 | Opus 5.6 | Sonnet 5.6; Opus 5.6 only after it failed |
| `watch` | the watcher, a scheduled or hourly check | Opus 5.6 `low` | Sonnet 5.6 | Sonnet 5.6 |
| `coordinate` | ongoing coordination | Astra | Astra or Opus 5.6 `low` | Astra `low` or Opus 5.6 `low` |
| `lookup` | low-stakes lookup or cross-check | Sonnet 5.6 | Helium, Haiku 5.5 or GPT-6 Luna | Helium, Haiku 5.5 or GPT-6 Luna |
| `research` | exploration and verification | GPT-6.2 Sol | GPT-6.2 Sol, Sonnet 5.6 or GPT-6.1 Terra; Opus 5.6 | GPT-6.2 Sol, GPT-6.1 Terra or Sonnet 5.6 |
| `review` | a judge, an adversary, a design review | `seats.md` | GPT-6.2 Sol `high`, GPT-6.2 Astra or Sonnet 5.6; Opus 5.6 | GPT-6.2 Sol `high`, GPT-6.2 Astra or Sonnet 5.6; Opus 5.6 |
| `plan` | the planner seat | `seats.md` | Opus 5.6 or GPT-6.2 Astra | GPT-6.2 Astra; Opus 5.6 |
| `deterministic` | counting, listing, renaming, a fixed script | no agent: run it | no agent: run it | no agent: run it |

- Name model and effort explicitly. Prefer the first available model in the cell and medium effort unless indicated. Respect the operator's choice.
- Code goes to Claude. Reach a model with the harness's own delegation, never another harness's CLI.
- Narrow unfinished work before increasing effort. Ask for evidence and gaps.
