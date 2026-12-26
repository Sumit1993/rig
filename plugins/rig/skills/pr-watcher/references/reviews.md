# Reviews

## Asking

CodeRabbit's allowance is one rolling window for every repo, so a request is spent, not sprayed.

- It reviews features, security, migrations and large PRs. Small, mechanical and routine ones (tests, docs, renames, dead code, config, a Dependabot minor or patch), and any repo where `rig-meta.sh get <repo> review_free` is true, merge without it once cleared and green. The lane labels such a PR `coderabbit_skip`; remove the label when the description or the changed files say otherwise.
- A change to a permission or a limit an agent runs under is never routine.
- `merge-line.py tick`, run by the machine's scheduler, asks for one review at a time; `add <n> --first` moves a blocker up. Without a scheduler, post `@coderabbitai review` alone in a comment.
- Ask again only for behaviour no finding asked for, never for commits that answer threads, fix CI, touch only tests or take the base in.
- `Rate limited` is not a review. `skipped` is not one either, except after a base merge, rebase or retarget, where the earlier review stands.
- Its limit is 100 files, counted after the base branch's `.coderabbit.yaml` `path_filters`.

## Answering

Whoever fixes a finding answers it: the lane launched for it, or the lane that holds its own PR.

- Read every review, thread and comment since the last pass. Outside-diff, nitpick and additional comments sit in the review body with no thread, and CodeRabbit edits its summary comment in place.
- Check each finding against the source. Fix every real one in this PR, by deleting or narrowing where you can; decline the rest with a reason.
- Reply in each thread once its fix is pushed: `@coderabbitai (agent, for the maintainer) Fixed in <sha>: <what>.` A finding with no thread gets one PR comment. Replies are limited to about 25 an hour across every PR.
- The reviewer that opened a thread closes it, never you (`no-thread-resolve` refuses it). Never write "resolve" in a reply: CodeRabbit reads it as a command. A thread left open without an answer gets one nudge; a declined finding it will not concede goes to the operator.
