#!/bin/bash
# Every harnesses.json target builds with exactly what the manifest lists, a broken manifest fails, and a built guard runs.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; D="$ROOT/dotfiles"
fails=0; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
check() { if eval "$2"; then echo "PASS: $1"; else echo "FAIL: $1"; fails=$((fails+1)); fi; }
. "$D/build-lib.sh"
listed() { rig_list "$1" "$2" | sort | tr '\n' ' '; }

jq '.targets.codex.skills -= ["pr-watcher"]' "$RIG_MANIFEST" > "$T/pointer.json"
jq '.targets |= with_entries(.value.skills -= ["tweet"])' "$RIG_MANIFEST" > "$T/unlisted.json"
bash "$D/build-codex-plugin.sh" "$T/codex" codex >/dev/null 2>"$T/err" &
bash "$D/build-agy-plugin.sh" "$T/agy" >/dev/null 2>&1 &
bash "$D/build-claude-plugin.sh" "$T/cw" claude-windows >/dev/null 2>&1 &
(
  cp -R "$RIG_SRC" "$T/source"
  RIG_SRC="$T/source"
  echo 'rig:pr-watcher' >> "$RIG_SRC/skills/organizer/SKILL.md"
  RIG_MANIFEST="$T/pointer.json" rig_check_target codex
) >/dev/null 2>"$T/pointer.out" &
wait
for pair in codex:"$T/codex" agy:"$T/agy" claude-windows:"$T/cw/plugins/rig"; do
  t=${pair%%:*}; dir=${pair#*:}
  check "$t skills are exactly the manifest's $(head -c 300 "$T/err")" '[ "$(ls "$dir/skills" | sort | tr "\n" " ")" = "$(listed "$t" skills)" ]'
done
check "codex hooks are exactly the manifest's" '[ "$(ls "$T/codex/hooks"/*.sh | xargs -n1 basename | sort | tr "\n" " ")" = "$(listed codex hooks)" ]'
check "a pointer to a skill the target lacks fails the build" 'grep -q "names skill pr-watcher" "$T/pointer.out"'
check "a skill in no target fails the manifest" '! (RIG_MANIFEST="$T/unlisted.json"; rig_check_manifest) >/dev/null 2>&1'
for t in codex agy; do check "$t doctrine builds" 'rig_doctrine "$t" "$D" | grep -q "organizer.*pr-watcher"'; done
echo '{"tool_name":"Bash","cwd":"/tmp","tool_input":{"command":"git stash"}}' | HOME="$T" CLAUDE_PLUGIN_ROOT="$T/codex" "$T/codex/hooks/safe-stash.sh" >/dev/null 2>&1; rc=$?
check "the built stash guard refuses a bare git stash" '[ "$rc" = 2 ]'
[ "$fails" -eq 0 ] && echo "all builder tests passed"; exit "$fails"
