# Slip-proofing: design for the distracted user

People use the product on a phone, mid-call, on a train, with a notification arriving. They know the right answer and still give the wrong one. The product steers them to the right path instead of trusting every input.

## 1. Why

- **Slips, not mistakes.** A mistake is a wrong goal; a slip is the right goal with the wrong action, and distraction and interruption cause slips. Better instructions fix mistakes, never slips; only design fixes slips (Norman, *The Design of Everyday Things*, ch. 5).
- **Situational impairment.** A healthy user on the move, or with divided attention, performs like a user with an impairment (Sears and others, "situationally induced impairments and disabilities"; Wobbrock). Design for that user, not the one at a desk.
- **Control beats warning.** Mistake-proofing (poka-yoke) prefers a control, which makes the wrong action impossible, to a warning, which only flags it (Shingo).
- **Confirms wear out.** People click through a dialog they see often; a warning used where undo was meant loses work (Raskin, "Never Use a Warning When You Mean Undo"; NN/g, "Confirmation Dialogs Can Prevent User Errors, If Not Overused").

## 2. The moves, strongest first

1. **Detect instead of asking.** Read the referrer, the installed agents, the repo, the sign-in state, and prefill the choice with it, visible and editable. A question the product could answer is one a distracted user answers wrong; a detected guess committed out of sight is a slip the product made.
2. **Constrain the input** so a malformed answer can't be given: a picker over free text, forgiving formats. An option is disabled only when the product can't carry it out, and says why; a choice the product merely doubts stays open.
3. **A safe, visible default**, shown, never hidden behind a step.
4. **Undo over "are you sure?"** The action runs at once and stays reversible for long enough to notice.
5. **A confirm only for what can't be undone.** The button names its effect ("Delete 3 worktrees", not "OK"), and the default is the safe choice.

Keep a committing or destructive target away from the common one, so one stray tap can't land on it.

## 3. Applying it

For each input and each commit point on a changed screen, ask: what does a distracted user, on a phone, get wrong here? Name the slip, then the strongest move that removes it. A move steers; it never blocks a person's own action (`AGENTS.md`, product stance). Its entry in the PR's frontend gate section lists each slip point and its move; a screen with none lists the inputs and commit points it checked.
