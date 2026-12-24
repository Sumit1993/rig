---
name: babysit-pr
description: "Load after gh pr create, when a review bot (coderabbitai) has posted on a PR, or when asked to watch, babysit, clear review debt on, or merge a PR."
metadata:
  version: "2.0.0"
---

# Babysit PR

Review bots are helpful, not always right. A PR is done when its findings are answered, checks are green and it merges through the gate.

`merge-line.py` below is `python3 <skill-dir>/../../scripts/merge-line.py`; `--help` lists its commands.

## Draft, then ready once

Keep the PR a draft while commits are still coming. It leaves draft once, when its work is complete and `ready_prs` in the project's `flow.json` has a place for it; `ready-limit` refuses one more. A blocker takes a place by turning another PR back to draft.

Batch pushes: a push on a ready PR runs all of CI and can cancel a review under way. A stack keeps one PR in CI: the layers above stay pushed branches with no PR until the one below merges, and fixes above it wait for that merge.

## Waiting

One watcher holds every ready PR until it merges or closes.

- In a multi-lane run it is one thread of its own (Sonnet 5.6, `medium`); with a single PR it is the thread that owns it.
- The watcher arms a watch on each PR and ends its turn; where no PR event can wake it, it waits inside its turn with `gh pr checks <n> --required --watch`.
- The watcher never polls with model turns, never waits on `mergeStateStatus`, never writes code and never reads a lane's transcript.

When it starts, and on every wake, it first fills the free ready places: the next finished drafts in the plan's order, never one labelled `blocked`, marked ready and watched. A fresh watcher, one a day, begins by reading the live state of every open PR, since a watch reports only what changes after it is armed. Then, for each PR, the first that fits:

| The PR | The watcher |
| --- | --- |
| merged or closed | marks it in the plan |
| red check | reads the failing log's cause first; a cancelled job or a runner failure is not a code fault |
| real red check, conflict, or a finding | sends it to the lane that built it when that thread was active within the last hour; otherwise, or when that lane does not take it, to a fresh lane with only the PR, its resume note and the evidence |
| `rig/cleared` is red | asks the organizer to read what changed |
| labelled `blocked`, and what it waited for has merged | removes the label and updates the branch (`gh pr update-branch <n>`) |
| held by a red default branch | asks the organizer for a fix lane, unless a `p0` PR for it is open |
| asked for a review twice, no answer | `merge-line.py add <n>` |
| green and still open | `merge-line.py why <n>` names what holds it |

It writes to the organizer only when something is blocked, needs a decision or needs clearing, one message per wake.

## The review queue

CodeRabbit reviews a PR when asked, and its allowance is a rolling window per developer across every repo.

- `merge-line.py tick`, run by the machine's scheduler, asks for one review at a time and waits for its answer: ready PRs with no red check and no open thread, never one that is a bot's, a release or labelled `coderabbit_skip`.
- `add <n> --first` moves a blocker up.
- Where no scheduler runs `tick`, the organizer posts `@coderabbitai review` itself, alone in its comment, under the same rules.
- Reviews are incremental, never per head. A commit that answers a finding is reviewed in that finding's thread. Ask for a re-review (`clear --review-again`) only for behaviour no finding asked for; never for commits that answer threads, fix CI, touch only tests, merge or rebase onto the base, or regenerate a lockfile.
- `Rate limited` is not a review. `skipped` is not one either, except after a base merge, rebase or retarget, where the earlier review stands. If the answer is `Action not completed`, fix that reason first.
- Its 100-file limit counts files after the base branch's `.coderabbit.yaml` `path_filters`; every other reviewer reads only those files too.

## Reviews

Read every comment and reply since your last one, from every review: review threads, review bodies (outside-diff, nitpick and additional comments sit there, with no thread) and PR comments.

- `references/reading-reviews.md` has the commands.
- CodeRabbit edits its summary comment in place, so re-read it every pass, and a large review spills into further comments.
- A thread you replied to is not done: read every reply after yours.

Verify every finding against the source before changing code. Fix every real finding in the PR rather than filing follow-ups; decline the rest with a written reason (unneeded guards, speculative edge cases). Prefer the fix that deletes or narrows code.

- Reply in each thread as soon as its fix is pushed, never holding the reply for CI: `gh api repos/{owner}/{repo}/pulls/<n>/comments/<root-id>/replies -f body='@coderabbitai (agent, for the maintainer) Fixed in <sha>: <what>.'`
- A decline says why, so CodeRabbit can accept it or push back.
- A finding outside any thread gets its answer in one PR comment.
- Replies have their own limit of about 25 an hour across every PR: highest severity first, and one answered `Rate Limit Exceeded` is sent again after the stated wait.
- The reviewer that opened a thread resolves it; the session never does (`no-thread-resolve` refuses it).
- Never write the word "resolve" in a reply: CodeRabbit reads it as a command.
- A thread the reviewer leaves open without answering, when it blocks a merge, gets one nudge: `@coderabbitai please look again: close this thread if the fix holds, or say what is still needed.`
- A declined finding CodeRabbit will not concede goes to the operator.

## Merging

- CodeRabbit reviews features, security, migrations and large PRs.
- Small, mechanical and routine ones (tests, docs, renames, dead code, config, a Dependabot minor or patch group), and any PR in a repo where `rig-meta.sh get <repo> review_free` is true, merge without it once read and green.
- A change to a permission or a limit an agent runs under is never routine.
- The lane labels a PR that merges without review `coderabbit_skip` when it opens it; the organizer removes the label when the diff says otherwise.

A PR merges only when:

- it is not a draft, has a proof line, every Done-when line is ticked or blocked by name (`work` §2), and a fix PR names its root cause and fix level;
- required checks are green (`gh pr checks <n> --required`);
- CodeRabbit has reviewed it unless labelled `coderabbit_skip`, and every finding is fixed or declined with a reason. A rate limit is never a pass, and nothing is reviewed after it merges;
- every thread is resolved by the reviewer that opened it;
- the organizer read this content and cleared it.

**Clearing.**

- `merge-line.py clear <n> <full sha>` records that the organizer read the diff against the Done-when, and the proof line with it; `--review-again` when the change holds behaviour no finding asked for.
- A clearance belongs to the content: merging the base in keeps it, and any other change turns `rig/cleared` red until the organizer clears again.
- Only the organizer clears, or the lane of a "full send" task.

**Who merges.**

- With the operator's consent, which is `auto_merge` in `flow.json`, `tick` merges a cleared PR once nothing holds it, one at a time and at the exact commit it checked.
- Never arm GitHub's own auto-merge: it stays on after a push, so `tick` turns it off.
- Without the consent, the organizer merges through the gate with `gh pr merge <n> --<merge_method> --match-head-commit <sha> --subject "<title> (#<n>)"`; with no `flow.json` the method is `merge`.
- Where `rig-meta.sh get <repo> merge_queue` is true, enqueue with the `enqueuePullRequest` GraphQL mutation instead.

A release PR, and one showing a screen the operator has not approved, are the operator's: label the second `needs-operator`, which holds it. A PR that must wait for another, such as the second of two migrations, is labelled `blocked` until the first has merged and it has taken the base in. Only a `p0` PR merges into a red default branch, so its fix carries that label.

A PR is merged only when `gh pr view <n> --json state` reads `MERGED`. A PR stacked on another is retargeted, and its base branch deleted, only after that. A body closing several issues repeats the keyword: `closes #a, closes #b`.
