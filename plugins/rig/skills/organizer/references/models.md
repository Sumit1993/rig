# Model selection

At launch read project `flow.json` field `models`, then `~/ai-context/models`, default `balanced`. Only the operator changes these. Honor explicit choices. Set model and effort through native delegation. Default to medium. Code goes to Claude.

| Task | Balanced | Best | Saving |
| --- | --- | --- | --- |
| `fix`, `build` | Sonnet 5.6, Opus 5.6 for complexity | Opus 5.6 | Same as balanced |
| `design`, `hard-bug` | Opus 5.6 | Opus 5.6 | Sonnet 5.6 first, Opus 5.6 after failure |
| `watch` | Sonnet 5.6 | Opus 5.6 low | Sonnet 5.6 |
| `coordinate` | Astra or Opus 5.6 low | Astra | Either low |
| `lookup` | Helium, Haiku 5.5 or GPT-6 Luna | Sonnet 5.6 | Same as balanced |
| `research` | GPT-6.2 Sol, Sonnet 5.6, GPT-6.1 Terra, then Opus 5.6 | GPT-6.2 Sol | Sol, Terra or Sonnet |
| `review` | Sol high, Astra, Sonnet, then Opus | `seats.md` | Same as balanced |
| `plan` | Opus or Astra | `seats.md` | Astra then Opus |

Run `deterministic` tasks directly. Narrow scope before raising effort.
