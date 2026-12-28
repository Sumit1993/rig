---
name: feature
description: "Load when you are the lane designing or building a change to what a person sees or does: \"we don't have X\", \"add a setting\", any UI work. Not for a wording or bug fix, nor for an organizer or a PR watcher."
metadata:
  version: "1.0.0"
---

# Feature

**A wording change, or a bug fix, needs none of this: go back to your role.** So is uneven spacing, unless it changes a shared size or rule. A nit that can recur ships with the check that catches it.

Everything else takes these steps in order. Each leaves one file in the card's folder, `backlog/assets/<card>/` (a subfolder per feature), or `docs/features/<name>/` with no board. **A step is done when its evidence, in bold, is there, not when its file is.** The next step is the lowest one without it.

- Anything new to do or see starts at 1, also on an existing screen.
- A change only to look or layout starts at 3.
- **Load `frontend`, and `impeccable` where installed, before you draw anything**, mock or sketch included.
- Only 2, 4 and 5 may say in one line why there is nothing to settle.

| File | The step | Open then |
| --- | --- | --- |
| `1-define.md` | What the person gets and **how they will know it works**, in their words. If it spans devices, which one shows each screen and who holds it. What the code already does about it. One name per thing, checked against the glossary. Under the heading **Where it comes from** (or in step 3): each thing's real source, live, snapshot or cached, and which the person expects. A mismatch is fixed first. Who owns it, who pays, its sign-in, its speed, or "unknown". What only the operator can decide. | |
| `2-why.md` | Why others solved it this way, the libraries that fit, each option in one line with its verdict, the choice, what it replaces and **Revisit when**: observable conditions. | `references/why-first.md`, `references/scale-and-standards.md` |
| `3-facts.md` | What the place is for, in a sentence. Tell identity, editable name and outside text apart. **Every fact it could show**, against the best products with such a place: keep, on hover or press, or cut, and why. **Every state of each kept thing**, loading, gone and unknown too, one icon each, and how each change moves inside the space it has. Background events get one quiet treatment. | |
| `4-ways.md` | **For every row and control**: hover, right-click, drag and drop, keyboard, touch, events, agent tools. "Nothing" is an answer, with why. | |
| `5-cases.md` | **A table: the case, and what must be true in it.** First the main job on something made a moment ago, then the worst: none, one, many, longest names, all failing, everything at once, two at once, not allowed. Every state is in some case. | |
| `6-page.html` | **A throwaway page the operator opens in one step and plays with**: real components, every case, the project's rules. Measure what moves; settle rules that clash. Before they see it, `6-page.md` beside it names **the guides used, and what your own critique found and fixed**. A built branch stands in only when they agreed for this card, quoted there as in step 7. | `references/ui-checks.md`, `references/slip-proofing.md` |
| `7-remarks.md` | The operator tries the page. **Their own words, dated: `28 Dec, operator: "..."`**, never a summary. Each changes the rule or check behind it and every screen that rule touches. Not done until **the card shows what they approved**: final pictures, those words, links to the step files, each ruling a decision, older rounds marked replaced. | |
| `8-build.md` | **The PR's link.** Product code starts here, after 7. Facts, states and cases move beside the code, with a check that every state has a case. Its test does the main job through the real screen on fresh real data (create, open and edit an uncommitted file). | `references/frontend-gate.md`, `lane` |
| `9-use.md` | The operator uses it on their own data, over days. **Their dated words.** | |

## Talking to the operator

You show the pictures and take the answer in your own thread (`lane` §5, the operator). Facts are yours to find, never theirs. Say what they would see, then ask the one question that changes the design most, worded so a plain yes takes your pick.

## Look and past choices

- A playing page settles facts, states and movement, never the product's look: that is in the design guide, judged at step 9, never from invented data.
- Later work researches again only when a **Revisit when** in `2-why.md` fires, and says which. The PR body carries `Libraries considered`; adopting one deletes the code it replaces.
