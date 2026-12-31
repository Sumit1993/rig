# Reviews

## Asking

Skip review entirely for `Sumit1993/rig`. Elsewhere require CodeRabbit for features, security, migrations, substantive behavior changes and agent permissions or limits. For mechanical changes (tests, docs, renames, dead code, config, Dependabot minor or patch) or `rig-meta.sh get <repo> review_free`, lanes apply `coderabbit_skip`. Remove unjustified skips. Budget 100 files after base `.coderabbit.yaml` path filters.

Scheduled `merge-line.py tick` requests reviews serially. Prioritize blockers with `add <n> --first`. Without scheduling post only `@coderabbitai review`.

Request another review only for unrelated new behaviour. Rate limits and skips never count. Previous reviews survive base updates, rebases and retargeting.

## Answering

The fixing lane reads threads, review bodies, comments and edited summaries. Verify against source. Fix real findings here or explain declines.

After pushing, reply per thread with `@coderabbitai (agent, for the maintainer) Fixed in <sha>: <what>.` Use one PR comment for unthreaded findings. Only the opening reviewer closes threads. Avoid “resolve” in replies. Nudge once, then escalate unresolved disagreements to the operator.
