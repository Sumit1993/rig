# Releases

The queue ends when merged work reaches users, not at the merges. You keep the cadence; a lane does §2 and §3.

## 1. Cadence, written on the board at the first wake

- A lane prepares the release PR for the operator when a milestone's rows have merged and the gate passes. Merging it is theirs.
- A merged install, upgrade, data-safety or privacy fix forces a patch release within 48 hours.
- Docs and site PRs that wait on a release merge in the hour it ships.

## 2. Docs, before the release PR

`rig-meta.sh get <owner/repo> docs` lists the repo's doc surfaces. For every PR merged since the last release, except docs-only and dependency ones, find the user-facing surface it changed (a command, a flag, a default, a screen, a `--help` string) and whether each doc says so. Fix the gaps in one PR:

- each stale sentence is true now, never "but now also"; false claims are deleted;
- every claim is checked against the code, and what you could not confirm is left out and named;
- the diff holds only docs, comments and usage strings. Read every non-Markdown file in it: behaviour changes slip into docs-only diffs;
- three or more moving parts at once get a worked example or a diagram; fewer get prose.

It merges after the code PRs in flight. Then look once more: is every command and flag that landed in the reference?

## 3. After the merge

Follow the release run until the release page and the package registry show the version. Prove it on the shipped artifacts through the public front door, on a clean machine: site, download, install, open, switch channel, upgrade. A script does it, not a lane's own tests. A release that fails is a blocker.
