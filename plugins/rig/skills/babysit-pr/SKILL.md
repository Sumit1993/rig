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

- **CodeRabbit** reviews a PR when summoned: `gh pr comment <pr> --body '@coderabbitai review'`. The organizer summons a PR once its head is settled and CI is green, ready PRs before drafts, never one labelled `coderabbit_skip` or in a review-free repo. Its allowance is a rolling window per developer across every repo, so a summon spends one review, but no timer of your own holds a summon: only its rate-limit reply (a comment and a `Review rate limited` check) closes the window, and `@coderabbitai rate limit` says when it reopens. A re-review has to buy something new: skip it when every commit since the last review only answers its threads, fixes CI, changes only tests, fixtures or snapshots, merges the base or regenerates a lockfile, at any severity, and summon it when those commits add behaviour the review never saw. If it answered the last summon `Action not completed`, fix that reason first. `Rate limited` and `skipped` answers are not reviews: summon again after the stated wait. The organizer arms a one-shot scheduled wake for that time, so a quiet PR still gets the retry; where nothing can be scheduled, it does not end its turn idle on that PR but waits in the turn until the stated time, then summons. Its 100-file limit counts files after the base branch's `path_filters`. Post the trigger alone; anything else in the body is read as chat.
- **Claude** (`claude[bot]`) runs where `<skill-dir>/../../scripts/rig-meta.sh get <repo> claude_lane` says so. `@claude review` re-checks open threads or reviews incrementally, `@claude full review` starts over. Its `claude-review-liveness` comment says what the last run did and on which `sha=`; `references/claude-verdicts.md` decodes it.

Every review, an agent's included, reads only the files the base branch's `.coderabbit.yaml` `path_filters` admit.

Once a PR is under review, its lane pushes only fixes to findings and red CI; new behaviour goes to a follow-up. Batch fixes into one push: every push on a ready PR can spend a review on a commit you are about to amend. A stack keeps one PR in CI: the layers above stay pushed branches with no PR until the one below merges. Work base first: get the base reviewed and merged before pushing fixes above it.

## Waiting

Handle what is already there, then watch the PR where the harness can wake you on its events, and end the turn. The organizer watches every ready PR in every repo from the moment it is ready; exactly one thread watches a PR, so a lane that watched its draft hands the watch over. Red checks and findings go to the lane that owns the PR; once the gate passes it reports one line, `PR #n ready to merge at <sha>`, and the organizer merges through the gate without re-reading it. An event never wakes a thread idle past its one-hour prompt cache; that work goes to a fresh thread given the PR number. Otherwise wait on CI with `gh pr checks <n> --required --watch`; a review that lands later is picked up at the next session start (`compass` Step 0). Never poll with model turns, never wait on `mergeStateStatus`, and say nothing when an event needs no action.

On every wake, quiet ones included, the organizer sweeps all open PRs before launching work: add any missing watch, explain or rerun each red check, request the reviews that are due, route findings, merge through the gate. Before ending a turn it checks that no ready PR is green, quiet for 15 minutes and still owed a review.

## Reviews

Read every comment and reply since your last one, from every review: review threads, review bodies (outside-diff, nitpick and additional comments sit there, with no thread) and PR comments. A large CodeRabbit review spills into PR comments longer than one tool output: list them, then read each by id.

```bash
gh api --paginate repos/{owner}/{repo}/issues/<n>/comments --jq '.[] | "\(.id) \(.user.login) \(.body|length)"'
gh api repos/{owner}/{repo}/issues/comments/<id> --jq .body > <file>
gh api graphql --paginate -F owner='{owner}' -F repo='{repo}' -F n=<n> -f query='query($owner:String!,$repo:String!,$n:Int!,$endCursor:String){repository(owner:$owner,name:$repo){pullRequest(number:$n){reviewThreads(first:100,after:$endCursor){pageInfo{hasNextPage endCursor} nodes{id isResolved path comments(first:100){nodes{databaseId author{login} body}}}}}}}' --jq '.data.repository.pullRequest.reviewThreads.nodes[] | select(.isResolved | not)'
gh api --paginate repos/{owner}/{repo}/pulls/<n>/reviews --jq '.[] | "\(.user.login) \(.commit_id[0:7])\n\(.body)"'
```

CodeRabbit keeps one summary comment at the top of the PR. It edits that comment in place as each review runs, so re-read it every pass: its creation time says nothing. A thread you replied to is not done. Read every reply after yours; CodeRabbit may ask or add something instead of resolving, and that reply needs an answer too.

Verify every finding against the source before changing code. Fix real bugs in the intended case; decline the rest with a written reason (unneeded guards, speculative edge cases, scope growth) and list them as follow-ups. A small finding on the PR's own surface is fixed in the PR; defer only one outside that surface, and then ask the operator. Prefer the fix that deletes or narrows code.

Start every reply to CodeRabbit with `@coderabbitai`, in its thread, and link the passing CI job when the finding is about behaviour, since it cannot run code: `gh api repos/{owner}/{repo}/pulls/<n>/comments/<root-id>/replies -f body='@coderabbitai Fixed in <sha>: <what>.'` A decline says why, so CodeRabbit can accept it or push back. A finding outside any thread gets its answer in one PR comment.

CodeRabbit replies are chat with their own limit of about 25 an hour across every PR. Reply highest severity first; replies past the limit wait for the next hour. A reply answered with `Rate Limit Exceeded` is unanswered: reply again after the stated wait. Never write the word "resolve" in a reply; CodeRabbit reads it as a command.

## Resolving threads

The reviewer that opened a thread resolves it; the session never does (`no-thread-resolve` refuses the GraphQL mutation).

- CodeRabbit closes a thread once your reply satisfies it. A thread it leaves open without answering gets one nudge: `@coderabbitai please look again: close this thread if the fix holds, or say what is still needed.`
- Claude re-judges open threads when a non-bot replies; a `fixed` verdict resolves the thread.
- A declined or deferred finding is resolved by the operator after the reason is posted in-thread.

## Merging

A PR that changes only tests, fixtures or snapshots gets `coderabbit_skip` from its owner and merges on green CI plus a proof line. So does a PR in a repo where `rig-meta.sh get <repo> review_free` is true, a docs or site repo the operator marks that way, and a PR that changes no behaviour: docs, prose, metadata, dead code, inert config, a release PR, a Dependabot minor or patch group.

A red default branch stops every merge but its fix. The organizer merges, and a lane under `full-send`, only when, on the current head:

- it is not a draft, has a proof line, every Done-when line is ticked or blocked by name (`work` §2), and a fix PR names its root cause and fix level;
- required checks are green (`gh pr checks <n> --required`);
- each reviewer has posted on this head (Claude's liveness shows a `reviewed <sha>` verdict for the head; CodeRabbit reviewed it or answered `Review finished`, unless the PR is labelled `coderabbit_skip` or every commit since its last review only fixes findings or CI, merges the base, or is trivial), and every finding is fixed or declined with a reason. A rate limit is never a pass, and a PR merged to the default branch is never reviewed afterwards: it waits for the limit to clear and the review is requested again before the merge;
- every thread is resolved by the reviewer that opened it.

Merge with a merge commit whose subject is the PR title: `gh pr merge <n> --merge --subject "<title> (#<n>)"`. Auto-merge (`gh pr merge <n> --auto --merge --subject "<title> (#<n>)"`) needs the operator's explicit consent, given per project or per session, and the organizer records where in the responsibilities file. With it, arm it only once CodeRabbit has reviewed the head and its findings are routed; the ruleset holds the merge until checks and threads clear, and a later push that adds behaviour runs `gh pr merge <n> --disable-auto` until the new head is reviewed. Without it, merge through the gate as above. A release PR is left for the operator. Where `rig-meta.sh get <repo> merge_queue` is true, enqueue with the `enqueuePullRequest` GraphQL mutation instead, and treat the PR as merged only when `gh pr view <n> --json state` reads `MERGED`. A PR stacked on another is retargeted, and its base branch deleted, only once the base reads `MERGED`. A body closing several issues repeats the keyword: `closes #a, closes #b`. Afterwards remove the worktree and branch.
