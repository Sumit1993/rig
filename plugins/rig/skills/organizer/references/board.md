# Board

Run `backlog` in the `plan` directory from `~/ai-context/<repo>/flow.json`. Use `--help` and `backlog agent-instructions task-creation` or `records` as appropriate. Rig policy wins. Public posts must stand alone.

## Cards

- Search first. Track operator requests and real blockers. Keep minor findings on PRs. Extract decisions and work from long documents. Generate overviews from Backlog.
- Use the operator's title, one to three sentences and up to three observable checks. Link documents, `backlog/assets/<card>/`, thread and branch or PR.
- Organizer orders. Assign the lane, which updates only its card and decisions it hears. Record current state and next action. When parking work, link reusable evidence, why it stopped and what resumes it. `--notes` replaces.
- Honour dependencies and `paused`, `on-hold`, `blocked` labels on cards or ancestors. Notes alone never hold work.
- Use `task ask` with a recommendation, `task list --needs-feedback` for open questions and `task answer` on agreement. Date broader rulings once in the operator's words, link affected cards and supersede old decisions.
- `merge-line.py tick` tracks PRs. Only the operator archives unfinished work. Archive Done at release.

## Recovery

Use `load` for assignments and capacity. On a gap, run `merge-line.py report --json` from the checkout. Supply `--lanes FILE` with current threadId, status and optional branch observations when available. Check recovery candidates, unpublished work and newly cleared dependencies against the card and live owner. Missing data never proves inactivity.

Resume an idle owner with the next approved action when no wake is pending. Confirm termination and preserve commits before replacement. Keep holds and open questions intact. Report only unresolved blockers or changed outcomes. No changes means silence.

## No board

Use issues (`issues.md`). Offer a board for multiple asks.

## Weekly handoff

From `<skill-dir>/../../scripts/` run:

- `bash borrowed.sh` — adopt or skip each upstream change and advance `data/borrowed.tsv` to the commit reviewed.
- `python3 drift.py --days 7` — address missed rules at their source in Rig. Prefer deletion.
