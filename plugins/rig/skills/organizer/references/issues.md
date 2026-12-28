# Issues

Use for outside reports and projects without a board. Link accepted work to its card where available.

## 1. Fold or file

Search open and closed issues and PRs with synonyms. Comment on matching open work (same files and verification). Honour closed rulings, commenting only with new facts. Otherwise file and link related issues or changed evidence. Group findings per surface.

## 2. Shape

Title by outcome. After the agent disclosure use:

```
## Goal
Two lines maximum.
## Done when
- [ ] Independently reproducible check
## Pointers
Files, #N - title, PRs
```

Keep comments under 25 lines. Include evidence and commands directly. For parked work add `Parked because <reason>` to Goal. For model limitations preserve prompt and failing check in a comment and retry on new models.

## 3. Rewrite, fold, close

Have a lane verify current claims against the remote default branch. Update Done when to reflect rulings and comment why. Close merged work as `completed` with PR. Before closing as `not planned` with `Folded into #m - title`, add a checkbox per member with title and surviving checks to the umbrella.

## 4. Labels and milestones

Where installed use only:

- `bug`, `enhancement`, `documentation`, `decision`
- `blocked`, `parked`, `needs-operator`
- `p0`, `p1`
- Bot and review labels

Allow two open version milestones with acceptance on line one. Report drift. Never create, rename or delete labels or milestones.

Without a board resume from the pinned issue's last comment. Take unblocked work in the earliest open milestone, `p0` then oldest. Batch startable issues touching the same files within 100 files.
