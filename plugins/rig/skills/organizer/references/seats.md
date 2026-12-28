# Seats and tiers

A seat names a model, not a route.

- Planner: Opus 5.6 at `medium`, with GPT-6.2 Astra at `medium` beside it or instead where a second view helps; Fable 5.2 only when the operator allows.
- Adversary: tries to break ideas, plans, specs and decisions before they are built (`judge`).
- Reader: Haiku 5.5 or GPT-6 Luna.

Follow `models.md` for dispatch.

| Model | Effort | Use for |
| :--- | :-: | :--- |
| Fable 5.2 | high | Planner seat when allowed: judgement calls, plan-hard problems, taste-critical output |
| GPT Astra | medium | Coordination across sessions, planning and independent challenges |
| Opus 5.6 | medium | Bounded complex implementation, new screens and hard bugs |
| GPT-6.2 Sol | medium | The adversary seat (`high`), research and verification; no code |
| Sonnet 5.6 | medium | Routine code, tests and mechanical migrations |
| GPT-6.1 Terra | medium | Sonnet's work outside code: queue review, mapping, logs, config, drafts |
| Haiku 5.5 | medium | Reading one thing at a time: file summaries, search, classification, small checked tasks; never coordinating, unattended runs or merge-readiness |
| GPT-6 Luna | medium | Haiku's work: reading one thing at a time |
| Gemini Helium | medium | Low-stakes lookups and secondary checks |

Within a tier, outside code, pick the provider by quota.
