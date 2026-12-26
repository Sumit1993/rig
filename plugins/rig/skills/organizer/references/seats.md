# Seats and tiers

A seat names a model, not a route.

- Planner: Opus 5.6 at `medium`, with GPT-6.2 Astra at `medium` beside it or instead where a second view helps; Fable 5.2 only when the operator allows.
- Adversary: tries to break ideas, plans, specs and decisions before they are built (`judge`).
- Reader: Haiku 5.5 or GPT-6 Luna.
- Organizer: the thread's own session model, Opus 5.6.

Ranked by tier, strongest first. The GPT models are weaker at coding. The level in `models.md` comes first.

| Model | Effort | Use for |
| :--- | :-: | :--- |
| Fable 5.2 | high | Planner seat when allowed: judgement calls, plan-hard problems, taste-critical output |
| GPT-6.2 Astra | medium | Judge tier: big challenges, hill-climb scores, a second view on a decision, plan-hard bugs; no code |
| Opus 5.6 (1M) | session | Organizer, planner seat, new screens and hard bugs |
| GPT-6.2 Sol | medium | The adversary seat (`high`), research and verification; no code |
| Sonnet 5.6 | medium | Most code; relating many items: issue and PR queue review, cross-issue mapping. Logs, well-scoped drafts |
| GPT-6.1 Terra | medium | Sonnet's work outside code: queue review, mapping, logs, config, drafts |
| Haiku 5.5 | medium | Reading one thing at a time: file summaries, search, classification, small checked tasks; never coordinating, unattended runs or merge-readiness |
| GPT-6 Luna | medium | Haiku's work: reading one thing at a time |
| Gemini 4 Hydrogen | medium | Low-stakes side work, mechanical tests and the council's jester; check its output |

Within a tier, outside code, pick the provider by quota.
