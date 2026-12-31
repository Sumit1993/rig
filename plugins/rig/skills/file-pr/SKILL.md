---
name: file-pr
description: "Use when asked to open or file a pull request, or at the filing step of an authorized delivery."
license: MIT
metadata:
  upstream: "https://github.com/t3dotgg/tstack/tree/b4260d887cf22bd26617cdf86847138577d46414/skills/file-pr"
  upstream_version: "b4260d887cf22bd26617cdf86847138577d46414"
  upstream_latest_seen: "b4260d887cf22bd26617cdf86847138577d46414"
  patched: "true"
  patch_note: "Respect draft requests, actual base, attribution and host tooling."
---

# File a PR

Find the intended remote, base and head. Check for an existing PR on that branch, including drafts. Reuse it. Compare the full branch diff against the fetched base and check for unrelated changes and private information. Push only the intended feature branch, with an explicit destination.

Follow the project's title conventions. Lead with the user-visible problem and outcome. Include verification, risks, skipped checks and relevant issues. Preserve existing descriptions and credit. Honor project requirements for scope, UI evidence and agent attribution. Check logs, links and images for sensitive data.

Use the host's PR tools. Respect draft requests and holds. When the change is verified and no hold requires a draft, open it ready for review. Verify the resulting link, base, head and draft status. Report those details. Filing alone grants no permission to merge or post follow-up comments.
