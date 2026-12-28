# Merging

Merge after `pr-watcher` §2. Reserve releases and `needs-operator` for the operator. Apply that label to unapproved screens. Without an organizer get one batch decision before clearing. Only `p0` can land on red.

- Use the queue when `rig-meta.sh get <repo> merge_queue` is true.
- With `auto_merge`, let `tick` serialize merges. Never enable GitHub auto-merge.
- Otherwise pin the cleared head and use `merge_method` (default `merge`). Review bot PRs manually under equivalent conditions because clearance is unavailable.

Confirm merge before retargeting stacks or deleting base branches. Keep dependents `blocked` until updated from the merged base.
