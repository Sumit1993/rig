---
name: babysit-pr
description: "Load after gh pr create, when a review bot (coderabbitai, claude) has posted on a PR, or when asked to watch, babysit, clear review debt on, or merge a PR."
metadata:
  version: "1.0.0"
---

# Babysit PR

Review bots are helpful, not always right. A PR is done when its findings are answered, checks are green and it merges through the gate.

## Async by default

Keep the PR a draft while commits are still coming, then mark it ready once. Reviews arrive on their own schedule:

- **CodeRabbit** reviews a PR when summoned: `gh pr comment <pr> --body '@coderabbitai review'`. The organizer summons a PR once its head is settled and CI is green, ready PRs before drafts, never one labelled `coderabbit_skip` or in a review-free repo. Its allowance is a rolling window per developer across every repo, so a summon spends one review, but no timer of your own holds a summon: only its rate-limit reply (a comment and a `Review rate limited` check) closes the window, and `@coderabbitai rate limit` says when it reopens. Reviews are incremental, never per head. A commit that answers a finding is reviewed in that finding's thread, however much code the fix takes: CodeRabbit resolving the thread is its review. Summon a re-review only for behaviour no finding asked for; never for commits that answer threads, fix CI, touch only tests, fixtures or snapshots, merge or rebase onto the base, retarget a stacked PR to the base, or regenerate a lockfile. If it answered the last summon `Action not completed`, fix that reason first. `Rate limited` and `skipped` answers are not reviews: summon again after the stated wait, except a `skipped` after a base merge, rebase or retarget, where the earlier review stands. The organizer arms a wake for that time, or waits in its turn where nothing can be scheduled. Its 100-file limit counts files after the base branch's `path_filters`. Post the trigger alone; anything else in the body is read as chat.
- **Claude** (`claude[bot]`) runs where `<skill-dir>/../../scripts/rig-meta.sh get <repo> claude_lane` says so. `@claude review` re-checks open threads or reviews incrementally, `@claude full review` starts over. Its `claude-review-liveness` comment says what the last run did and on which `sha=`; `references/claude-verdicts.md` decodes it.

Every review, an agent's included, reads only the files the base branch's `.coderabbit.yaml` `path_filters` admit.

Get the complete work into the PR, also while it is under review; only a push other than a fix earns a re-review. Batch pushes: every push on a ready PR can spend a review on a commit you are about to amend. A stack keeps one PR in CI: the layers above stay pushed branches with no PR until the one below merges. Work base first: get the base reviewed and merged before pushing fixes above it.

## Waiting

One thread watches a PR: the one that owns it, from the moment it is ready until it merges. It arms the watch, ends its turn, and handles its own red checks and review findings, open threads before CI. Where no PR event can wake it, it waits on CI inside its turn with `gh pr checks <n> --required --watch`. It writes to the organizer when the PR is ready, `PR #n ready at <sha>`, and when it needs a decision it cannot make; never to report progress, CI or a push. The organizer watches a PR only while another thread waits for it to merge. A PR with no live owner goes to a fresh thread given its number. Without an organizer, a review that lands later is picked up at the next session start (`compass` Step 0). Never poll with model turns, never wait on `mergeStateStatus`, and say nothing when an event needs no action.

The organizer sweeps all open PRs in one pass on its scheduled wake, before launching work: request the reviews that are due, merge through the gate, and find a new owner for a PR that has none. It reads a lane's thread only when its PR has not moved for two sweeps, and answers a lane only when it asked something.

## Reviews

Read every comment and reply since your last one, from every review: review threads, review bodies (outside-diff, nitpick and additional comments sit there, with no thread) and PR comments. A large CodeRabbit review spills into PR comments longer than one tool output: list them, then read each by id.

The `gh` commands for each are in `references/reading-reviews.md`.

CodeRabbit keeps one summary comment at the top of the PR. It edits that comment in place as each review runs, so re-read it every pass: its creation time says nothing. A thread you replied to is not done. Read every reply after yours; CodeRabbit may ask or add something instead of resolving, and that reply needs an answer too.

Verify every finding against the source before changing code. Fix every real finding in the PR rather than filing follow-ups; decline the rest with a written reason (unneeded guards, speculative edge cases). Prefer the fix that deletes or narrows code.

Start every reply to CodeRabbit with `@coderabbitai`, in its thread; link the passing CI job once there is one, but never hold a reply for CI: `gh api repos/{owner}/{repo}/pulls/<n>/comments/<root-id>/replies -f body='@coderabbitai Fixed in <sha>: <what>.'` A decline says why, so CodeRabbit can accept it or push back. A finding outside any thread gets its answer in one PR comment.

CodeRabbit replies are chat with their own limit of about 25 an hour across every PR. Reply highest severity first; replies past the limit wait for the next hour. A reply answered with `Rate Limit Exceeded` is unanswered: reply again after the stated wait. Never write the word "resolve" in a reply; CodeRabbit reads it as a command.

## Resolving threads

The reviewer that opened a thread resolves it; the session never does (`no-thread-resolve` refuses the GraphQL mutation).

- Reply in each thread as soon as its fix is pushed, then wait: CodeRabbit closes the thread or answers. Never post the PR-wide `@coderabbitai resolve`. A thread it leaves open without answering, when it blocks a merge, gets one in-thread nudge: `@coderabbitai please look again: close this thread if the fix holds, or say what is still needed.`
- Claude re-judges open threads when a non-bot replies; a `fixed` verdict resolves the thread.
- A declined or deferred finding is resolved by the operator after the reason is posted in-thread.

## Merging

A PR that changes only tests, fixtures or snapshots gets `coderabbit_skip` from its owner and merges on green CI plus a proof line. So does a PR in a repo where `rig-meta.sh get <repo> review_free` is true, a docs or site repo the operator marks that way, and a PR that changes no behaviour: docs, prose, metadata, dead code, inert config, a release PR, a Dependabot minor or patch group.

A red default branch stops every merge but its fix. The organizer merges, and a lane under a "full send" (`AGENTS.md` §Reporting and merging), only when, on the current head:

- it is not a draft, has a proof line, every Done-when line is ticked or blocked by name (`work` §2), and a fix PR names its root cause and fix level;
- required checks are green (`gh pr checks <n> --required`);
- each reviewer has reviewed the PR (Claude's liveness shows a `reviewed <sha>` verdict; CodeRabbit reviewed it or answered `Review finished`, unless labelled `coderabbit_skip`), no commit since adds behaviour no finding asked for, and every finding is fixed or declined with a reason. A rate limit is never a pass, and a PR merged to the default branch is never reviewed afterwards: it waits for the limit to clear and the review is requested again before the merge;
- every thread is resolved by the reviewer that opened it.

Merge with a merge commit whose subject is the PR title: `gh pr merge <n> --merge --subject "<title> (#<n>)"`. Auto-merge (`gh pr merge <n> --auto --merge --subject "<title> (#<n>)"`) needs the operator's explicit consent, given per project or per session, and the organizer records where in the responsibilities file. With it, arm it only once CodeRabbit has reviewed the PR and its findings are routed; the ruleset holds the merge until checks and threads clear, and a later push that adds behaviour no finding asked for runs `gh pr merge <n> --disable-auto` until it is reviewed. Without it, merge through the gate as above. A release PR is left for the operator. Where `rig-meta.sh get <repo> merge_queue` is true, enqueue with the `enqueuePullRequest` GraphQL mutation instead, and treat the PR as merged only when `gh pr view <n> --json state` reads `MERGED`. A PR stacked on another is retargeted, and its base branch deleted, only once the base reads `MERGED`. A body closing several issues repeats the keyword: `closes #a, closes #b`.
