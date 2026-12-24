---
name: judge
description: "Load before anyone tries to break an idea, plan, spec, approach or decision ahead of building it: a second opinion, a challenge, a rebuttal of objections, or when the operator says \"council\"."
metadata:
  version: "1.0.0"
---

# Judge

The adversary seat tries to break a proposal before anyone acts on it. It is not the author, the planner or a merge authority. It never reviews code: that is CodeRabbit's, on the PR (`pr-watcher` §3). A built screen may be judged on its flow, from the running app.

## 1. Who

GPT-6.2 Sol at `high`, whenever a challenge helps; GPT-6.2 Astra at `medium` when the change is big: a new surface, a data format, or something hard to undo. Either does its own reading, without subagents. When neither can be reached, a fresh Opus 5.6 delegate at `medium`, and the record says who judged. Never the author's own context. The agent doing the work starts the round and reads the result.

"Council" from the operator means several providers at once: `references/council.md`.

## 2. A round

The task is `review-contract.md` from this skill's folder, verbatim, then the proposal. It runs read-only.

The run failed, whatever it says, when the holder read nothing, reported an error or a refusal, or gave `survived` with no sources.

## 3. Objections

- Check each claim and its source yourself. Record it accepted, refuted with evidence, or unresolved.
- Fix what you accept, then start a fresh delegate with the previous result, the changed target and your answer to each objection. IDs persist: open, fixed or withdrawn.
- The budget is one round and one rebuttal. Stop when no material objection is open; one still open after that goes to the operator.
- Copy the decision and its deciding evidence into the issue, PR or plan. A delegate's transcript is never cited. A source nobody could reach is a stated gap.
