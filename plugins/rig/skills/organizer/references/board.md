# Board

Use `backlog` in the configured `plan` folder. Without a board use `issues.md`.

## Cards

Search before creating. Record outcome, up to three observable checks, owner, next action and links to thread, evidence, branch or PR. The organizer orders work. Lanes update their cards. Preserve reusable evidence and resume conditions when parking. `--notes` replaces.

Respect dependencies and inherited `paused`, `on-hold` and `blocked` labels. Notes alone never hold work. Use `task ask`, `task list --needs-feedback` and `task answer`. Date shared rulings once in the operator's words and link affected cards. Archive Done at release. Only the operator archives unfinished work.

## Recovery

Check `load` for assignments and capacity. For gaps run `merge-line.py report --json` from the checkout. Supply `--lanes FILE` with current threadId, status and optional branch observations when available.

Verify candidates, unpublished work and cleared dependencies against live owners. Missing data never proves inactivity. Respect holds and open questions. Resume idle owners without pending wakes. Confirm termination and preserve commits before replacement. Report only changed outcomes or unresolved blockers.

## Weekly handoff

From `<skill-dir>/../../scripts/` run `bash borrowed.sh` and `python3 drift.py --days 7`. Record adopted or skipped upstream revisions in `data/borrowed.tsv`. Fix drift at the source.
