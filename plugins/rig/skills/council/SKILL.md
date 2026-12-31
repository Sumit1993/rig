---
name: council
description: "Use only when the user explicitly requests a council or multi-model critique."
license: MIT
metadata:
  upstream: "https://github.com/t3dotgg/tstack/tree/b4260d887cf22bd26617cdf86847138577d46414/skills/council"
  upstream_version: "b4260d887cf22bd26617cdf86847138577d46414"
  upstream_latest_seen: "b4260d887cf22bd26617cdf86847138577d46414"
  patched: "true"
  patch_note: "One independent read-only round. Report in chat without scoring or editing the PR."
---

# Council

Run three read-only delegates in parallel (one flagship model from each of
three different providers at high reasoning effort, such as Claude Opus, GPT
Sol, and Gemini Pro, or whichever models the user names).

Give each delegate the same proposal or diff. Ask for concrete risks and
supporting evidence. For code reviews, ask them to flag low-value or redundant
tests and not deduct points for missing permanent tests on narrow fixes or UI
polish when proof is provided.

## One round

- Verify each delegate's findings against the code as results arrive, but do
  not edit files until all delegates finish the round.
- Keep the review read-only. Separate real bugs from nits and explain
  disagreements with evidence.

## Reporting

Report all results in the thread.
