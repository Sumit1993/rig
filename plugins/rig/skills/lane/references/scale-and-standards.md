# Scale and standards: one doc every choice is judged against

Every project declares its target scale and quality bar in one repo doc, and every lane judges its choices against it. Without the doc, each lane guesses the scale from the code in front of it and picks for today's size.

## 1. The doc

One file in the repo, linked from its agent instructions (`AGENTS.md` or `CLAUDE.md`). It holds:

- **Scale headed for**: the shapes the product must survive, not today's numbers. Platforms and how they are signed and shipped, release channels, installs per machine, users, integrations, auth, how long data lives.
- **Library bar**: what a library must be to be adopted: widely used, maintained (released in the last year, or stable by design), typed, runs in the repo's stack without an extra server.
- **Handwritten code**: accepted only for the product's own logic, or where no library fits, and the PR says which.
- **Compatibility**: what is promised to older installs or callers, and from which version. A choice that rests on compatibility names the promise.

A repo with none gets one drafted by the first lane that needs it, as its own small PR; the operator confirms the scale.

## 2. Using it

- A brief points at the doc; the lane reads it before its research.
- A library verdict, a design choice or a fix level that the doc's scale would break is wrong at any size today.
- A change in the doc is a changed premise: recorded decisions that rest on the old text are revisited (`issue-work.md` §2, trigger 5).
