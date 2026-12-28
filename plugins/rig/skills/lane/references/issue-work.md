# Fixes

## 1. Before code

The PR must explain root cause, patch, guard, structural prevention and prevention across surfaces. Choose the highest feasible level. Explain tradeoffs and future costs.

## 2. Reconsider the approach

Run `feature` step 2 only for:

- Repeat failures, third fixes or a second red CI round. Fix recurring findings across the class immediately.
- Timeout, retry, sleep, skip or allowlist workarounds. Get an adversary's opinion first, or the planner's if unavailable.
- Slow external feedback. Find local tooling before retrying.
- Handwritten equivalents of maintained libraries, triggered `Revisit when` conditions or patches costlier than replacement.

The watcher counts distinct heads with failing required jobs (all jobs if none required), including failures before cancellation. Before triggering CI again, link each failure and record local reproduction or disposition, including base failures and hosted-only checks.

## 3. Every fix

- Fix flaky tests. Never quarantine or accept a passing rerun alone.
- Test failure, empty, timeout, revocation, upstream removal and deprecation paths. Sync deletions too.
- Lift dependency caps and fix breakage instead of pinning old versions.
