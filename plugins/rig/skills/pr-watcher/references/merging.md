# Merging

Merge any PR that meets `pr-watcher` §2 without asking, except a release PR and one labelled `needs-operator`.

- Where `auto_merge` is true in `flow.json`, `tick` does, one at a time, at the exact commit it checked. Never arm GitHub's own auto-merge: it stays on after a push.
- Otherwise you do, pinned to the cleared head: `gh pr merge <n> --<merge_method> --match-head-commit <sha>`; with no `flow.json` the method is `merge`.
- A bot's PR can't be cleared: read it and merge it by hand under the same conditions.
- With no organizer, ask the operator once for the whole list, then clear and merge each one they grant.
- Where `rig-meta.sh get <repo> merge_queue` is true, enqueue it instead.

Held:

- A release PR and a screen the operator has not approved are theirs: label the second `needs-operator`.
- A PR that waits for another, such as the second of two migrations, is labelled `blocked` until the first has merged and it has taken the base in.
- Only a `p0` PR merges into a red default branch.

Merged means GitHub says so. Retarget a stacked PR, and delete its base branch, only after that. A body closing several issues repeats the keyword: `closes #a, closes #b`.
