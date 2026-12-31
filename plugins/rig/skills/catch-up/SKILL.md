---
name: catch-up
description: "Use when the user asks for a catch-up or a brief on an existing thread, task or PR."
license: MIT
metadata:
  upstream: "https://github.com/t3dotgg/tstack/tree/b4260d887cf22bd26617cdf86847138577d46414/skills/catch-up"
  upstream_version: "b4260d887cf22bd26617cdf86847138577d46414"
  upstream_latest_seen: "b4260d887cf22bd26617cdf86847138577d46414"
  patched: "true"
  patch_note: "Keep the assessment and briefing read-only. Omit close, comment, cleanup and rebase steps."
---

# Catch Up

Get the user back into flow on an old thread with minimal cognitive load.
Read only. Leave branches, PRs, issues, watches and thread state untouched.

## 1. Check if the work is still needed

Verify against live GitHub and the current default
branch:

- Was our PR already merged or closed?
- Does the problem still exist on the default branch (not fixed, removed, or
  obsoleted by newer architecture)?
- Is a core teammate already further along (merged fix or further-along open
  PR)?
- Is it still significant enough to deserve the user's attention?

Choose **DROP** only when the evidence is clear. Choose **CONTINUE** when the
work is still needed or when dropping is a borderline call.

## 2. Recommend DROP or CONTINUE

**ELI5:** Leave the thread unsettled and summarize in plain English so the
user can scan it in 15 seconds (no commit logs or diff play-by-play):
- **What this is:** one sentence on the problem and why it still matters.
- **Where it's at:** PR/issue link, what's built, rebase/rework status, and
  live CI/review state.
- **What's left:** 1–3 bullets on actual blockers or remaining work.
- **Next step:** one concrete action or single decision, recommendation
  first.
