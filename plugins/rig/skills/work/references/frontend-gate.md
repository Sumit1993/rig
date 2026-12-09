# The frontend gate: route by what the change affects

A frontend change loads the skills its rows name, not one fixed list. Each skill holds its own detail, so this file only routes. Load each as a skill, since reading its files skips its workflows; a skill only the user can invoke is read from its folder instead.

## 1. Routing

A row matches on what the change affects: the surfaces it renders, the platform, the library and the behaviour, not the files it edits or the PR's title. A shared token, component or API reaches every screen that renders it. Copy alone matches only the first row.

| The change affects | The author loads |
| --- | --- |
| Any rendered screen, web or native | impeccable `clarify` on its copy; `slip-proofing.md` |
| A screen's look or behaviour, beyond copy | impeccable `audit`, every dimension (its native variant on native), then `polish` |
| A new web component or control | `web-design-guidelines` |
| App UI: tools, dashboards, settings | `interface-design` |
| Errors, forms, loading, offline or permission states | impeccable `harden` |
| How data renders: lists, cards, tables, names, counts | `break-ui`, on the repo's existing fixtures or harness, adding no toggle |
| Web motion, new or changed | `review-animations` and `animation-performance`; new motion also `animate`, several moving parts `choreograph` |
| Web drag, swipe, sheets or gestures | `gestures` and `apple-design` |
| Native motion, gestures or sheets (React Native, Expo) | `animate-expo` |
| A web app on a phone, or a paired device | `mobile-native` |
| Toasts built on Sonner | `ask-sonner` |

The author runs its rows before the repo's UI check. The repo's own design rules (a `DESIGN.md`, a project skill) are each skill's input, never a reason to skip its row.

## 2. Review, before the PR leaves draft

1. **Design review.** Opus at `high`, a fresh context that did not write the change. It runs impeccable `critique` by critique's own method for the platform and the harness, including its declared degraded mode, against a runnable build where one exists. Its input also includes screenshots at each size and theme, plus the empty, error and loading states. It judges with `apple-design` and `emil-design-eng` as lenses and `slip-proofing.md` as the standard. Where Opus can't be reached, the nearest tier runs, and the record names it.
2. **UX adversary.** The `adversary` seat on the flow, judging against `slip-proofing.md`; its fallback and round budget are `adversary`'s.

## 3. The record

The PR body has a "Frontend gate" section with one entry per matched row and per review pass. Each entry gives:

- the head SHA it ran on and the surface or state it covered;
- its outcome: completed, inapplicable (with the reason) or blocked (by what);
- one checkable artifact showing the skill's own finished output: `audit`'s scores on every dimension, `critique`'s report, `break-ui`'s list of what broke, the review's record. A detector run alone completes no row. One report or matrix may cover several entries when it shows their full scope;
- for a shared token, component or API, every screen it reaches;
- every open material finding and what was done about it.

A commit after that SHA that changes a reviewed surface reopens that entry. The gate fails on any of these:

- a matched row with no entry;
- a completed entry whose artifact isn't the skill's finished output;
- a shared change missing a screen it reaches;
- a blocked review pass, which keeps the PR in draft and goes to the operator;
- a verdict on an older UI.

The organizer checks the section when the PR leaves draft and again before merge.
