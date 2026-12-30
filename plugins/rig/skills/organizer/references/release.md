# Releases

## 1. Cadence

Record timing on the board. Prepare the release PR after milestone acceptance. Only the operator merges it. Merged install, upgrade, data-safety or privacy fixes require a patch within 48 hours. Land dependent docs and site PRs in the release hour.

## 2. Docs

Use `rig-meta.sh get <owner/repo> docs`. Compare shipped surfaces since the last release against code, including flags, defaults, UI and help. Consolidate corrections after pending code lands. Remove false claims, flag unverifiable ones and illustrate complex flows. Check the diff for accidental behavior changes and recheck late arrivals.

## 3. Delivery

Verify release page and registry. Exercise public site, download, install, launch, channel switching and upgrade by script on a clean machine using published artifacts. Treat failures as blockers.
