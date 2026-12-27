# The board and the project's files

A project whose `~/ai-context/<repo>/flow.json` names a board folder as `plan` keeps its work on that Backlog.md board: run `backlog` in that folder, `--help` first. Nothing posted online may depend on it.

**The board is the only plan.** Nobody keeps a second list of work, state, decisions or questions, in a file or in memory; an overview is a `backlog` command, never written by hand. Long documents are fine when a card links them; work or a ruling found in one moves to a card or a decision.

| File | Holds |
| --- | --- |
| rig's role skills | how the work is done, in every project |
| `flow.json` | the limits |
| the board | the work and its order, who has it, where it stands, questions, decisions |
| `ORGANIZER.md`, `LANES.md` | what is true only of this project; never a restated or contradicted role rule |

## Cards

- A card says what the person gets, in a title in the operator's words and one to three sentences, how they will know it works, in up to three checks a person can make, and links the rest: research and specs are board documents, pictures sit in `backlog/assets/<card>/`, code is the PR.
- Look for a card that covers the work before adding one. Only the operator's asks and real blockers become cards; a small finding is fixed in the PR it belongs to, or named once in the report.
- You own the board's order. A lane writes only on its own card, and the rulings it hears.
- The lane is the assignee; its thread's link and its branch or PR are references. `Plan` is filled when work starts. The notes say where the work stands and the one next step: replace them (`--notes`), no diary.
- A question for the operator goes on the card it blocks (`task ask`), with your pick; `task list --needs-feedback` lists them.
- `merge-line.py tick` moves a card with its PR. Merged with checks still open, it comes back to In Progress: list it for the operator or launch a lane to finish it.
- Only what the operator said is a decision: in their words, dated, written the same turn, linked on the cards it governs. A new ruling supersedes the old one. A choice inside one card is the answer to its question (`task answer`).
- `merge-line.py load` names cards nobody touched for 30 days: archive them, and tell the operator in one line. At a release, archive the Done ones. Archived cards can be searched and brought back.

## No board

GitHub issues are for other people's reports and automation. A project with no board keeps its work in issues (`issues.md`); when the operator hands you several asks, offer a board.

A rule that turns out to be needed in every project goes to rig, not into a project file.

## Weekly

At the handoff, run both:

- `bash <skill-dir>/../../scripts/borrowed.sh` shows what changed upstream in the parts rig borrows; the operator or you take or skip each, and the line in `data/borrowed.tsv` moves to the commit read.
- `python3 <skill-dir>/../../scripts/drift.py --days 7` counts whether threads follow the rules. A rule that isn't followed is fixed at its cause in rig: deleted, moved to where the role sees it, or made a small check.
