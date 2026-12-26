# Screen design: before a screen is built

For a new or reworked screen, panel or menu. A one-word fix, or a bug fix on a known screen, skips it.

1. **Purpose and facts.** Say in one sentence what the place is for. List every fact and linked thing it could show, comparing the best products that have such a place. Mark each keep, on hover or press, or cut, with why ("already on this screen at …").
2. **States.** List every state of each kept thing, including loading, gone and unknown. Each state has one icon. Say how each change of state moves, inside the space the thing already has.
3. **Ways in.** For every row and control, say what hover, right-click, drag and drop, the keyboard and touch do. "Nothing" is an answer, with why.
4. **Worst-case data.** Generate it from steps 1 and 2: none, one, many, the longest names, all failing, everything at once. Every state stands in some case.
5. **Check every case.** Build a playing page of real components and try each case on it against the project's rules, `ui-checks.md`, `slip-proofing.md` and the frontend skill's guides. Play it and measure what moves; stills don't count. List each rule that contradicts another or the operator, and settle it before the build.
6. **Show the operator.** Each remark changes the rule or the check behind it, and every screen that rule touches, so no remark is needed twice.

## The overall look

The playing page settles one screen's facts, states and movement, never the product's look: don't ask the operator to choose a look from invented data. The screen then goes into the build the operator uses, on their own data, and stays open to their remarks for days of real use. Those remarks are the design work. Offer another colour or style as a switch in that build, after the main screens are settled.

## Where it lives

- These steps: here.
- A project's look rules: its own design guide.
- A screen's facts, states and cases: a file beside its code, which a check reads and fails on a state no case has or a way in left unanswered.
