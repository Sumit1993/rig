#!/bin/bash
# borrowed.sh — what changed upstream in the parts rig borrows, listed in data/borrowed.tsv. It changes nothing.
set -u
list="$(cd "$(dirname "$0")/.." && pwd)/data/borrowed.tsv"
bad=0
while IFS=$'\t' read -r repo file commit _ where; do
  case "$repo" in ''|'#'*) continue ;; esac
  if ! changed=$(gh api "repos/$repo/compare/$commit...HEAD" --jq ".files[] | select(.filename == \"$file\" or .previous_filename == \"$file\") | .status" </dev/null); then
    echo "could not check $repo $file"; bad=1; continue
  fi
  [ -n "$changed" ] && echo "$changed: $repo $file -> $where
  https://github.com/$repo/compare/${commit:0:12}...HEAD"
done < "$list"
[ "$bad" = 0 ] && echo "checked every borrowed part"
exit "$bad"
