# The frontend gate: route by what the change affects

A frontend change loads the skills its rows name, not one fixed list. Each skill holds its own detail, so this file only routes. `impeccable` loads as a skill, since reading its files skips its workflows. The others are guides of the `frontend` skill: load it once, then read the guides your rows name.

## 1. Routing

A row matches on what the change affects: the surfaces it renders, the platform, the library and the behaviour, not the files it edits or the PR's title. A shared token, component or API reaches every screen that renders it. Copy alone matches only the first row.

| The change affects | The author uses |
| --- | --- |
| Any rendered screen, web or native | impeccable `clarify` on its copy; `slip-proofing.md`; `ui-checks.md` |
| A screen's look or behaviour, beyond copy | impeccable `audit`, every dimension (its native variant on native), then `polish` |
| A new web component or control | `web-design-guidelines` |
| App UI: tools, dashboards, settings | `interface-design` |
| Errors, forms, loading, offline or permission states | impeccable `harden` |
| How data renders: lists, cards, tables, names, counts | `break-ui`: its report on the cases of `5-cases.md`, or its own dataset where there are none, through the repo's fixtures or test harness in place of its toggle |
| Web motion, new or changed | `review-animations` and `animation-performance`; new motion also `animate`, several moving parts `choreograph` |
| Web drag, swipe, sheets or gestures | `gestures` and `apple-design` |
| Native motion, gestures or sheets (React Native, Expo) | `animate-expo` |
| A web app on a phone, or a paired device | `mobile-native` |
| Toasts built on Sonner | `ask-sonner` |

The author runs its rows before the repo's UI check. The repo's own design rules (a `DESIGN.md`, a project skill) are each skill's input, never a reason to skip its row.

## 2. Review, before the PR leaves draft

1. **Design review.** Opus at `medium`, a fresh context that did not write the change. It judges the running screens and reads no diff: code review is CodeRabbit's. It runs impeccable `critique` by critique's own method for the platform and the harness, including its declared degraded mode, against a runnable build where one exists. Its input also includes screenshots at each size and theme, plus the empty, error and loading states. It runs `ui-checks.md` itself, judges against `slip-proofing.md`, and adds a lens only where the change affects its subject: `apple-design` for motion, gestures, materials or typography, `emil-design-eng` for a component's interactions and polish. Where Opus can't be reached, the nearest tier runs, and the record names it.
2. **UX adversary, only for a new or changed flow.** The adversary seat on the flow (`judge`), judging against `slip-proofing.md`, with its fallback and budget.

Run scripts before judges: walk each changed thing by script and look at the shots. A serious fault blocks or loses someone's work, tells them something wrong, or can't be done by keyboard or on a phone. One left in needs the operator's yes; small faults alone don't call for another round.

## 3. The record

The PR body has a "Frontend gate" section with one entry per matched row and per review pass. A row the change plausibly reaches but the author judges unmatched gets an entry too, marked inapplicable with its reason; the design review confirms or rejects each such claim. A designed screen's entry links its `3-facts.md`. Each entry gives:

- the head SHA it ran on and the surface or state it covered;
- its outcome: completed, inapplicable or blocked (by what);
- for each skill or step the row names, a checkable artifact of its own finished output: `audit`'s scores on every dimension, `polish`'s changes, `critique`'s report, `break-ui`'s list of what broke, `ui-checks.md`'s pass or fail per check with its shot, the review's record. A detector run alone completes nothing. One report or matrix may cover several steps when it shows each one's full scope;
- for a shared token, component or API, every screen it reaches;
- every open material finding and what was done about it.

Link each picture and report at the commit that made it, never at a branch. `merge-line.py check` needs a picture; it leaves a report to the reader. Session ids, local paths and board cards never go on the PR.

A commit after that SHA that changes a reviewed surface reopens that entry. The gate fails on any of these:

- a matched row with no entry;
- a step with no artifact of its finished output;
- an inapplicable claim the design review did not confirm;
- a shared change missing a screen it reaches;
- any blocked entry, author row or review pass, which keeps the PR in draft and goes to the operator;
- a verdict on an older UI.

The watcher checks the section when the PR leaves draft and again before merge.
