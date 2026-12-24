# Gates, rulesets and parking

A broken gate blocks every PR in the repo, including the one that fixes it.

- Ask whether the gate should exist before asking how to fix it.
- Prefer a setting to a workflow, but change a ruleset or branch protection only on the operator's ask.
- Never ship a change whose own merge depends on the thing it changes. Nothing joins the required checks until one live PR has passed through it, watched. Product PRs never queue behind gate PRs.
- Never bypass a gate (`--admin`, `--no-verify`, skip flags): it cannot be undone. When a gate blocks the only fix, escalate.
- When a label gate is the only red check, add the label yourself, except on release PRs and for the review labels.
- A thread you or a lane closed does not count as closed by its reviewer.
- A PR that is superseded, out of scope or no longer applies gets a comment stating so and stays open. A draft its batch carried is the exception: it is closed.
