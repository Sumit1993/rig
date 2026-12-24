---
name: docs-drift
description: "Load before merging a release PR on a repo whose registry entry has a docs block, or when docs drift is suspected."
metadata:
  version: "3.0.0"
---

# Docs drift

Features ship and their PR descriptions say so, while the docs stay behind. Users read the docs.

**Find.** `rig-meta.sh get <owner/repo> docs` lists the repo's doc surfaces; check the list against the working tree. For every PR merged since the last release, except docs-only and dependency ones, find which user-facing surface it changed (a command, a flag, a default, a screen, a `--help` string) and whether each doc surface says so. Record a gap as `<file>:<line>`, what it says, what is true. Rank them: wrong, incomplete, nice to have.

**Fix.** One branch, one docs PR.

- Rewrite each stale sentence so it is true now, never "but now also", and delete false claims.
- Check every claim against the code before writing it: verbs against the dispatcher, fields against the serializer, defaults against the config. Leave out what you cannot confirm and say so.
- The docs build passes, and the diff holds only docs, comments and usage strings. Read every non-Markdown file in it one by one: behaviour changes slip into "docs-only" diffs.

**Show it.** A passage that makes the reader hold three or more moving parts at once (a resolution order, a state machine, a pipeline, a comparison) carries one artifact: a worked example first, then a terminal transcript, then a diagram in the repo's own idiom with theme colours. A screenshot is for something truly graphical, and names what would make it stale. Below three parts, prose is enough.

**Last.** Merge the docs PR after the code PRs in flight, then look once more: is every command and flag that landed in the reference?
