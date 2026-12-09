# The frontend gate: route by what the change touches

A frontend change loads the skills its rows name, not one fixed list. Each skill holds its own detail, so this file only routes. Load each as a skill, since reading its files skips its workflows; a skill only the user can invoke is read from its folder instead.

## 1. Routing

| The change touches | The author loads |
| --- | --- |
| Any screen | impeccable `clarify`, then `polish`; `web-design-guidelines` on the changed files; `slip-proofing.md` |
| App UI (tools, dashboards, settings) | `interface-design` |
| Errors, forms, loading, offline or permission states | impeccable `harden` |
| Lists, cards, tables or user data | `break-ui` with worst-case data |
| Motion, new or changed | `review-animations` and `animation-performance`; new motion also `animate`, several moving parts `choreograph` |
| Drag, swipe, sheets or gestures | `gestures` and `apple-design` |
| A phone layout or a paired device | `mobile-native` |
| Toasts | `ask-sonner` |
| React Native or Expo | `animate-expo` |

The author runs its rows before the repo's UI check. A row matches on what the diff touches, not on the PR's title. The repo's own design rules (a `DESIGN.md`, a project skill) are each skill's input, never a reason to skip its row.

## 2. Review, before the PR leaves draft

1. **Design review.** Opus at `high`, a fresh context that did not write the change. It runs impeccable `critique` on the changed screens, which includes the detector, and judges with `apple-design` and `emil-design-eng` as lenses and `slip-proofing.md` as a standard. Its input is screenshots at each size and theme, plus the empty, error and loading states.
2. **UX adversary.** Sol at `high`, loading `adversary`, on the flow; it judges against `slip-proofing.md` too.
3. Up to 3 rounds, until neither holds a material objection.

A seat the route cannot reach runs on the nearest tier, and the PR names the model that ran; a substitute is never reported as the seat.

## 3. The PR body

A "Frontend gate" section, one line per row matched and per skill loaded: the skill, its one material finding and what was done, or "none". Then each review round's verdict, with the model and effort that gave it. A matched row with no line, or a skill named without a finding or "none", fails the gate; the organizer checks the section against the diff before review.
