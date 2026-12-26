# The board and the project's files

A project whose `~/ai-context/<repo>/flow.json` names a board folder as `plan` keeps its work on that Backlog.md board: run `backlog` in that folder, `--help` first. The board is the record, and nothing posted online may depend on it.

Each fact has one home. Where two files say the same, delete one.

| File | Holds |
| --- | --- |
| rig's role skills | how the work is done, in every project |
| `flow.json` | the limits |
| the board | the work and its order, who has it, what waits for the operator, the operator's decisions |
| `ORGANIZER.md`, `LANES.md` | what is true only of this project; never a restated or contradicted role rule |

## Cards

- A card says what the person gets, in a title in the operator's words and one to three sentences, how they will know it works, in up to three checks a person can make, and links the rest: research and specs are board documents, pictures sit in `backlog/assets/<card>/`, a ruling is a decision, code is the PR.
- Look for a card that covers the work before adding one. Only the operator's asks and real blockers become cards; a small finding is fixed in the PR it belongs to, or named once in the report.
- You own the board's order. A lane writes only on its own card.
- The lane is the assignee, with the thread id in a note; the branch or PR is a reference. `Plan` is filled when work starts; no diary.
- Put the PR's link on its card: `merge-line.py tick` then moves the card with the PR. Merged with checks still open, it comes back to In Progress: list it for the operator or launch a lane to finish it.
- Only what the operator said is a decision, with its date; a ruling that replaces it archives the old one.
- `merge-line.py load` names cards nobody touched for 30 days: archive them, and tell the operator in one line. At a release, archive the Done ones. Archived cards can be searched and brought back.

## No board

GitHub issues are for other people's reports and automation. A project with no board keeps its work in issues (`issues.md`); when the operator hands you several asks, offer a board.

A rule that turns out to be needed in every project goes to rig, not into a project file.

## Weekly

At the handoff, run both:

- `bash <skill-dir>/../../scripts/borrowed.sh` shows what changed upstream in the parts rig borrows; the operator or you take or skip each, and the line in `data/borrowed.tsv` moves to the commit read.
- `python3 <skill-dir>/../../scripts/drift.py --days 7` counts whether threads follow the rules. A rule that isn't followed is fixed at its cause in rig: deleted, moved to where the role sees it, or made a small check.
