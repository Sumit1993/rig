---
name: babysit-pr
description: "Use when asked to watch a PR through CI or review, or during an explicitly requested delivery workflow."
license: MIT
metadata:
  upstream: "https://github.com/t3dotgg/tstack/tree/b4260d887cf22bd26617cdf86847138577d46414/skills/babysit-pr"
  upstream_version: "b4260d887cf22bd26617cdf86847138577d46414"
  upstream_latest_seen: "b4260d887cf22bd26617cdf86847138577d46414"
  patched: "true"
  patch_note: "Use native watches, respect project review gates and leave resolution to reviewers."
---

# Babysit PR

## Waiting

Never write your own polling or `sleep` loop. Use one watcher per PR:

- **In T3 Code:** Handle current checks and comments first, then call
  `watch_pull_request` and end your turn. Call `unwatch_pull_request` before
  handing off, blocking, or asking the user a question.
- **Outside T3 Code:** Use native PR notifications. If unavailable, report
  pending checks and hand back without claiming to be watching.

If a wake needs no action, end your turn silently (never post "still waiting").
If watching fails on GitHub rate limits, check
`gh api rate_limit --jq .resources.graphql` and use REST endpoints
(`gh api repos/<owner>/<repo>/pulls/<n>` and `.../commits/<sha>/check-runs`)
when GraphQL is low.

## Reviews and CI

- Check the latest push and all unresolved threads. Verify every bot
  finding against the code before changing anything, and separate real breaks
  from CI flakes.
- Read `.macroscope/check-run-agents/*.md` if present before replying to
  Macroscope findings.
- Honor the repository's CodeRabbit requirements. Avoid duplicate requests.
- Explain false positives with evidence. Leave resolution to the reviewer.
- Keep the PR small: prove each fix, keep a permanent test only if it clears
  the repo's testing bar, and prefer deleting or narrowing code. If review
  fixes start growing the PR meaningfully, stop immediately and check with the
  user.

## Base branch and merge

- Run `git fetch` and check the actual base before calling the PR ready or merging
  (`watch_pull_request` alerts on conflicts, not `BEHIND`). Rebase if `BEHIND`,
  `DIRTY`, or if new base commits touch this PR's files.
- If another PR makes this one obsolete, unwatch, report it, and ask before
  closing unless closure was authorized.
- Merge only if explicitly requested; otherwise unwatch and report that the PR
  is ready.
