# Stacks, pushes and batches

- A PR leaves draft once, when its work is complete and it has a place.
- Batch pushes: a push on a ready PR runs all of CI and can cancel a review under way.
- A stack keeps one PR in CI. The layers above stay pushed branches until the one below merges.
- For related unreviewed PRs, reuse one PR and its owner. Keep the combined diff within the review budget of 100 files. Avoid delaying ready work for unfinished changes.
- Preserve commits, findings and proof from each source. Link the replacement on every card before closing superseded PRs. Verify each current tip is an ancestor of the combined remote head.
