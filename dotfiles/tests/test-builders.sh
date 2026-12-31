#!/bin/bash
# Every harnesses.json target builds with exactly what the manifest lists, a broken manifest fails, and a built guard runs.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; D="$ROOT/dotfiles"
fails=0; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
check() { if eval "$2"; then echo "PASS: $1"; else echo "FAIL: $1"; fails=$((fails+1)); fi; }
. "$D/build-lib.sh"
listed() { rig_list "$1" "$2" | sort | tr '\n' ' '; }

jq '.targets.codex.skills -= ["tweet"]' "$RIG_MANIFEST" > "$T/pointer.json"
jq '.targets |= with_entries(.value.skills -= ["tweet"])' "$RIG_MANIFEST" > "$T/unlisted.json"
bash "$D/build-codex-plugin.sh" "$T/codex" codex >/dev/null 2>"$T/err" &
bash "$D/build-agy-plugin.sh" "$T/agy" >/dev/null 2>&1 &
bash "$D/build-claude-plugin.sh" "$T/cw" claude-windows >/dev/null 2>&1 &
(
  cp -R "$RIG_SRC" "$T/source"
  RIG_SRC="$T/source"
  echo 'rig:tweet' >> "$RIG_SRC/skills/backlog/SKILL.md"
  RIG_MANIFEST="$T/pointer.json" rig_check_target codex
) >/dev/null 2>"$T/pointer.out" &
wait
for pair in codex:"$T/codex" agy:"$T/agy" claude-windows:"$T/cw/plugins/rig"; do
  t=${pair%%:*}; dir=${pair#*:}
  check "$t skills are exactly the manifest's $(head -c 300 "$T/err")" '[ "$(ls "$dir/skills" | sort | tr "\n" " ")" = "$(listed "$t" skills)" ]'
done
check "codex hooks are exactly the manifest's" '[ "$(ls "$T/codex/hooks"/*.sh | xargs -n1 basename | sort | tr "\n" " ")" = "$(listed codex hooks)" ]'
check "a pointer to a skill the target lacks fails the build" 'grep -q "names skill tweet" "$T/pointer.out"'
check "a skill in no target fails the manifest" '! (RIG_MANIFEST="$T/unlisted.json"; rig_check_manifest) >/dev/null 2>&1'
for t in codex agy; do check "$t doctrine builds" 'rig_doctrine "$t" "$D" > "$T/$t.md" && sed "1,2d" "$T/$t.md" | cmp - "$D/AGENTS.md"'; done
echo '{"tool_name":"mcp__test__pull_request_create","tool_input":{"draft":true}}' | HOME="$T" CLAUDE_PLUGIN_ROOT="$T/codex" "$T/codex/hooks/ready-limit.sh" >/dev/null 2>&1; rc=$?
check "the built ready limit permits a draft" '[ "$rc" = 0 ]'
[ "$fails" -eq 0 ] && echo "all builder tests passed"; exit "$fails"
