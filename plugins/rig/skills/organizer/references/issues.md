# Writing issues

For a project with no board, and for issues other people opened. With a board, an issue that becomes our work gets a card that links it, and is closed when that card is done.

Search open and closed issues and PRs first, with synonyms. Filing without searching is how one story ends up in three issues.

## 1. Fold or file

| The best hit is | Do |
| --- | --- |
| Open, same unit of work (same files, same verification) | Comment on it. Do not file. |
| Closed, and its ruling still covers this | Act on the ruling. Comment only with a new fact. |
| Closed, and wrong now | File new; Pointers names it with the evidence that changed. |
| Related, a different unit | File; Pointers names it. |
| Nothing | File. |

Findings on one surface are one umbrella issue. When an issue and a ruling disagree, the ruling wins and the issue is rewritten to match.

## 2. Shape

The title is the outcome. The body has three sections and the agent marker line:

```
## Goal
At most two lines.
## Done when
- [ ] A check a stranger can run: a file, a command, an observable result.
## Pointers
Files, `#N - title`, PRs. No summaries.
```

- Evidence and exact commands go in one comment, copied in: a local path is a broken link to anyone else. A comment is the decision and its delta, under 25 lines.
- A parked issue adds one line to Goal: `Parked because <reason>`. One parked because no model could do it keeps the prompt and the failing check in a comment, and is run again when a new model ships.
- An umbrella's Done when has one checkbox per folded member with its `#N - title`, and the member's surviving checks under it.

## 3. Rewrite, fold, close

- Every present-tense claim ("main is red", "not built") is checked against the remote default branch first, never a working tree; an organizer has a lane check it.
- A ruling that changes the work edits the body's Done when; the comment holds the why.
- Done means merged. Close done work as `completed` with a pointer to the PR; close a fold as `not planned` with `Folded into #m - title`, after the umbrella's edit has landed.

## 4. Labels and milestones

Nine labels, and nothing else, in every repo that has them installed. A repo without them is not drift: leave labels and milestones off.

| kind | state | priority |
| --- | --- | --- |
| `bug`, `enhancement`, `documentation`, `decision` | `blocked`, `parked`, `needs-operator` | `p0`, `p1` |

Bot labels and the review labels (`coderabbit_skip` and the like) are mechanism, not vocabulary. A milestone is titled with the version it ships, `0.5.0`; a repo has at most two open, and line one of its description is the done-when. Never create, rename or delete either: report drift to the operator in one line.

Without a board, the last comment on the repo's pinned issue says where the previous session stopped, and the order is the lowest open milestone, `p0` first, then oldest, skipping `blocked`. An issue with no milestone is not startable. Pick a batch, not an issue: the lead plus every startable issue on the same files, in one PR under the reviewer's 100-file limit.
