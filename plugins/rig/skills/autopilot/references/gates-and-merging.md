# Gates, merging, bypasses and parking

The `autopilot` sections a run needs when it touches a gate, a merge or a sign-off.

## 7. Gates and rulesets: flip the setting, do not build the machine

A broken gate blocks every PR in the repo, including the PR that fixes it.

- Ask whether the gate should exist at all before asking how to fix it. Decide per subsystem, not per hole.
- Prefer a setting to a workflow. Rulesets are editable through the API, atomically, with no PR, but only on the operator's ask: never change a ruleset or branch protection unasked.
- Never ship a change whose own merge depends on the thing it is changing. Flip the setting first, then land the code. Nothing joins `required_status_checks` until one live PR has passed through it, watched. Product PRs never queue behind gate PRs.

## 8. Merging: through the gate

Mechanics are `babysit-pr`, merging. Specific to unattended:

- Merge only when CI is green and every review thread resolved by the reviewer that opened it. A thread the session or a lane resolved does not count.
- Arm auto-merge only with the operator's explicit consent, per project or per session, recorded in the responsibilities file. Armed before the reviewer has finished it fires the moment CI goes green, and `required_review_thread_resolution` has nothing left to block on.
- Without that consent the organizer merges through the gate without asking; a lane merges only under a "full send" (`AGENTS.md` §Reporting and merging). A release PR, and a PR that needs the operator's sign-off (§10, park for sign-off), are left for the operator, and the second gets the `needs-operator` label.
- With a standing grant on a classic repo: one at a time, checking the gate after each. Every merge puts the other open PRs behind the base, auto-merge never updates a branch in that state, and nothing tells you. Go and look. Rebase the PRs you are parking at the end of the drain, not the start.

## 9. Never bypass a ruleset or a gate

When a gate blocks the only fix available, escalate. A bypass cannot be undone.

- Never bypass a gate (`--admin`, `--no-verify`, skip flags).
- A real dilemma goes to the planner seat (§6, the planner seat).

## 10. Park anything that needs the operator to sign off

- Work that changes what the operator sees or owns goes to green and stops: interface shape, exported API, architecture naming, scope. Never merge it.
- Nothing else waits on the operator. Under a merge grant, a PR merges once its proof shows the change works; a product question goes to the organizer, not to a hold.
- When a label gate is the only red check, the agent adds the label itself, except on release PRs and for `coderabbit_review` and `claude_review`.
- PRs that have diverged, been superseded or gone obsolete get a comment stating the state and stay open. A PR earns the comment when its body puts it outside current scope, it carries an open question only the operator can answer, or its diff no longer applies.
- Every parked item goes in the plan file's decision list as a specific question with options, never "needs review".
