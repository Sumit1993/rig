# Stacks, pushes and batches

- A PR leaves draft once, when its work is complete and it has a place; `ready-limit` refuses one more.
- Batch pushes: a push on a ready PR runs all of CI and can cancel a review under way.
- A stack keeps one PR in CI. The layers above stay pushed branches until the one below merges.
- When two or more finished drafts on one surface wait for a place, a fresh lane makes them one PR, runs the checks once on the result, and lists each draft with its proof.
  - The batched drafts are labelled `blocked`, "carried by #n", and you close them when the batch merges.
  - A draft that turns the batch red is taken out and goes on alone.
  - The batch stays under the reviewer's 100 files. A finished draft never waits for an unfinished one.
  - A blocker and a migration travel alone; a reviewed PR never joins a batch.
