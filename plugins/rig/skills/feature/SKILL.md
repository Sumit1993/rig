---
name: feature
description: "Load when you are the lane designing or building a change to what a person sees or does: \"we don't have X\", \"add a setting\", any UI work. Not for a wording or bug fix, nor for an organizer or a PR watcher."
metadata:
  version: "1.0.0"
---

# Feature

**A wording change, or a bug fix on something that exists, needs none of this: go back to your role.** Uneven spacing or alignment is such a fix, unless it changes a shared size or a rule other screens use. A nit that can come back elsewhere ships with the check that catches it.

Everything else goes through these steps in order. Each leaves one file in the card's folder, `backlog/assets/<card>/`, or `docs/features/<name>/` with no board. Look in that folder first: **the next step is the lowest number with no file.** A short step still leaves its file, and a step with nothing to settle says why in one line.

- Anything the person could not do or see before starts at 1, on a screen that exists too.
- A change only to how what is already there looks or is laid out starts at 3.

| File | The step | Open then |
| --- | --- | --- |
| `1-define.md` | What the person gets and how they will know it works, in their words. What the product already does about it, found in the code. One name for each thing, checked against the project's glossary; say where the operator's word clashes with it. Where its data comes from and who owns it, who pays, which sign-in it uses and how long it takes: each found or marked unknown. What only the operator can decide. | |
| `2-why.md` | Why others solved it this way, the libraries that fit, the choice and what would reopen it. | `references/why-first.md`, `references/scale-and-standards.md` |
| `3-facts.md` | One sentence on what the place is for. Tell a thing's identity, its editable name and text from outside apart. Every fact and linked thing it could show, comparing the best products that have such a place: keep, on hover or press, or cut, with why ("already on this screen at …"). Every state of each kept thing, with loading, gone and unknown, one icon each (something that happened in the background gets one quiet treatment everywhere, not an icon on every row), and how each change of state moves inside the space the thing has. | |
| `4-ways.md` | For every row and control: hover, right-click, drag and drop, keyboard, touch, and what events and agent tools reach it. "Nothing" is an answer, with why. | |
| `5-cases.md` | Worst-case data made from 3 and 4: none, one, many, longest names, all failing, everything at once, two doing it at once, someone not allowed to. Every state is in some case. | |
| `6-page.html` | A throwaway playing page of real components that opens in one step, shows the state it is in and has every case on it, tried against the project's rules and the frontend skill's guides. Measure what moves; stills don't count. List rules that contradict each other or the operator, and settle them. | `references/ui-checks.md`, `references/slip-proofing.md` |
| `7-remarks.md` | The operator tries the page. Each remark changes the rule or check behind it, and every screen that rule touches, so none is needed twice. | |
| `8-build.md` | The PR. Product code starts here, after 7. Facts, states and cases move beside the code, where a check fails on a state no case has or a way in left unanswered. | `references/frontend-gate.md`, `lane` |
| `9-use.md` | The build the operator uses, on their own data, over days. Their remarks are the design work. | |

## Talking to the operator

You show the pictures and take the answer in your own thread (`lane` §5, the operator). A file records; it is not the question. Facts are yours to find, never theirs. In the reply, say what they would see and do, ask the one question that changes the design most, with your pick, and word it so a plain yes takes the pick and the rest.

## The overall look

A playing page settles one screen's facts, states and movement, never the product's look: don't ask the operator to choose a look from invented data. The look is judged at step 9. Offer another colour or style as a switch there, after the main screens are settled.

## What is already decided

- A project's look rules live in its own design guide.
- `2-why.md` holds the choice, what it replaces, each option in one line with its verdict, and **Revisit when**: observable conditions. Later work reads it and researches again only when one fires, saying which. The PR body carries `Libraries considered`; adopting one deletes the code it replaces, and the PR shows the net change.
