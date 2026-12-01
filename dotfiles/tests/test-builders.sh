#!/bin/bash
# Builds every harnesses.json target into a temp dir and checks what crossed, the manifest checks
# that fail a build, and two shipped hooks run from the built Codex plugin. Refs #169.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
D="$ROOT/dotfiles"
fails=0; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
check() { if eval "$2"; then echo "PASS: $1"; else echo "FAIL: $1"; fails=$((fails+1)); fi; }
. "$D/build-lib.sh"
listed() { rig_list "$1" "$2" | sort | tr '\n' ' '; }

# --- every target builds
bash "$D/build-codex-plugin.sh" "$T/codex" codex >/dev/null 2>"$T/err"; check "codex builds $(head -c 300 "$T/err")" '[ -d "$T/codex/skills" ]'
bash "$D/build-agy-plugin.sh" "$T/agy" >/dev/null 2>&1; check "agy builds" '[ -f "$T/agy/plugin.json" ]'
bash "$D/build-claude-plugin.sh" "$T/cw" claude-windows >/dev/null 2>&1; check "claude-windows builds" '[ -f "$T/cw/.claude-plugin/marketplace.json" ]'
check "a target of another kind is refused" '! bash "$D/build-codex-plugin.sh" "$T/x" agy >/dev/null 2>&1'

# --- what crossed equals the manifest
for pair in codex:"$T/codex" agy:"$T/agy" claude-windows:"$T/cw/plugins/rig"; do
  t=${pair%%:*}; dir=${pair#*:}
  check "$t skills are exactly the manifest's" '[ "$(ls "$dir/skills" | sort | tr "\n" " ")" = "$(listed "$t" skills)" ]'
  check "$t carries a build stamp" 'jq -e --arg t "$t" ".target == \$t and (.commit | length > 6)" "$dir/.rig-build.json" >/dev/null'
  check "$t ships no skill tests" '[ -z "$(find "$dir/skills" -type d \( -name tests -o -name __pycache__ \))" ]'
done
check "codex hooks are exactly the manifest's" '[ "$(ls "$T/codex/hooks"/*.sh | xargs -n1 basename | sort | tr "\n" " ")" = "$(listed codex hooks)" ]'
check "codex gets every hooks/lib file (json.sh included)" '[ -f "$T/codex/hooks/lib/json.sh" ] && [ -f "$T/codex/hooks/lib/gh-command.sh" ] && [ -f "$T/codex/hooks/lib/report-guard.sh" ]'
check "codex gets rig-meta.sh with its registry" '[ -x "$T/codex/scripts/rig-meta.sh" ] && [ -f "$T/codex/data/repo-meta.json" ]'
check "codex hooks.json registers only PreToolUse" 'jq -e "(.hooks | keys) == [\"PreToolUse\"]" "$T/codex/hooks/hooks.json" >/dev/null'
check "codex matchers are Bash or Agent only" \
  'jq -e "[.hooks.PreToolUse[].matcher] | all(. == \"Bash\" or . == \"Agent\")" "$T/codex/hooks/hooks.json" >/dev/null'
check "every codex hooks.json command has its script" \
  '[ -z "$(jq -r ".hooks[][].hooks[].command" "$T/codex/hooks/hooks.json" | sed -E "s#.*hooks/([^\"]+)\".*#\1#" | while read -r h; do [ -f "$T/codex/hooks/$h" ] || echo "$h"; done)" ]'
check "no agents cross to codex or agy" '[ ! -e "$T/codex/agents" ] && [ ! -e "$T/agy/agents" ]'
check "agy gets no hooks" '[ ! -e "$T/agy/hooks" ]'
check "claude-windows drops autopilot" \
  '[ ! -e "$T/cw/plugins/rig/skills/autopilot" ]'
check "no SKILL.md keeps a metadata.harnesses tag" '! grep -lE "^[[:space:]]+harnesses:" "$ROOT"/plugins/rig/skills/*/SKILL.md'

# --- the checks that fail a build (a manifest copy with one change each)
variant() { jq "$1" "$RIG_MANIFEST" > "$T/m.json"; }
variant '.targets |= with_entries(.value.skills -= ["tweet"])'
check "a skill in no target and not unshipped fails" '! RIG_MANIFEST="$T/m.json" bash -c ". \"$D/build-lib.sh\"; rig_check_manifest" 2>/dev/null'
variant '(.targets |= with_entries(.value.skills -= ["tweet"])) | .unshipped.skills.tweet = "test"'
check "the same skill under unshipped passes" 'RIG_MANIFEST="$T/m.json" bash -c ". \"$D/build-lib.sh\"; rig_check_manifest" 2>/dev/null'
variant '.targets.codex.skills += ["no-such-skill"]'
check "a declared skill that does not exist fails" '! RIG_MANIFEST="$T/m.json" bash -c ". \"$D/build-lib.sh\"; rig_check_manifest" 2>/dev/null'
variant '.targets.claude.hooks -= ["safe-stash.sh"] | .targets.codex.hooks -= ["safe-stash.sh"] | .unshipped.hooks["safe-stash.sh"] = "test"'
check "claude hooks must match hooks.json" '! RIG_MANIFEST="$T/m.json" bash -c ". \"$D/build-lib.sh\"; rig_check_manifest" 2>/dev/null'
variant '.targets.codex.skills -= ["babysit-pr"]'
out=$(RIG_MANIFEST="$T/m.json" bash "$D/build-codex-plugin.sh" "$T/y" codex 2>&1 >/dev/null)
check "codex without babysit-pr fails closure (compass names it)" '[ -n "$out" ] && grep -q "names skill babysit-pr" <<<"$out"'
variant '.targets.codex.runtime -= ["scripts/rig-meta.sh"]'
out=$(RIG_MANIFEST="$T/m.json" bash "$D/build-codex-plugin.sh" "$T/y" codex 2>&1 >/dev/null)
check "codex without rig-meta.sh fails closure" 'grep -q "uses scripts/rig-meta.sh" <<<"$out"'
variant '.targets.codex.runtime -= ["hooks/lib/json.sh"]'
out=$(RIG_MANIFEST="$T/m.json" bash "$D/build-codex-plugin.sh" "$T/y" codex 2>&1 >/dev/null)
check "codex without json.sh fails closure" 'grep -q "uses hooks/lib/json.sh" <<<"$out"'
variant '.targets["claude-windows"].allow_refs = {}'
out=$(RIG_MANIFEST="$T/m.json" bash "$D/build-claude-plugin.sh" "$T/y" claude-windows 2>&1 >/dev/null)
check "an allow_refs entry is what lets babysit-pr point at full-send" 'grep -q "babysit-pr.*names skill full-send" <<<"$out"'

# --- shipped hooks run from the built Codex plugin, Codex payload shape
mkdir -p "$T/home" "$T/bin" "$T/repo"
git -C "$T/repo" init -q && git -C "$T/repo" remote add origin https://github.com/prismalens/sreforge.git
printf '#!/bin/bash\necho "chore(main): release 1.2.0"\n' > "$T/bin/gh"; chmod +x "$T/bin/gh"
payload() { jq -n --arg cwd "$T/repo" --arg cmd "$1" '{session_id: "s", transcript_path: null, cwd: $cwd,
  hook_event_name: "PreToolUse", model: "gpt-6.1-sol", turn_id: "t", tool_name: "Bash", tool_use_id: "c", tool_input: {command: $cmd}}'; }
run_built() { payload "$2" | HOME="$T/home" PATH="$T/bin:$PATH" CLAUDE_PLUGIN_ROOT="$T/codex" "$T/codex/hooks/$1" >/dev/null 2>&1; echo $?; }
check "built safe-stash blocks a bare git stash" '[ "$(run_built safe-stash.sh "git stash")" = 2 ]'
check "built safe-stash passes a named stash push" '[ "$(run_built safe-stash.sh "git stash push -u -m wip")" = 0 ]'

# --- doctrine: the core, then each overlay in order
rig_doctrine codex "$D" > "$T/doc.md"
check "codex doctrine carries the core, then the t3 overlay" '[ "$(grep -nE "^# (Stance|Host: T3 Code)" "$T/doc.md" | cut -d: -f2- | tr "\n" "|")" = "# Stance|# Host: T3 Code|" ]'
check "codex doctrine header names its overlay" 'head -1 "$T/doc.md" | grep -q "from dotfiles/AGENTS\.md + host/t3\.md\."'
check "claude imports the t3 overlay" '[ "$(rig_overlays claude)" = "host/t3.md" ]'
check "agy yields no overlays" '[ -z "$(rig_overlays agy)" ]'
check "agy doctrine succeeds without overlays" 'rig_doctrine agy "$D" > "$T/agy-doc.md" 2>/dev/null'
check "agy doctrine header names AGENTS.md without an overlay" 'head -1 "$T/agy-doc.md" | grep -q "^<!-- Generated by rig .*from dotfiles/AGENTS\.md\. " && ! head -1 "$T/agy-doc.md" | grep -q "+"'
check "agy doctrine body equals AGENTS.md alone" 'sed "1{/^<!-- Generated by rig/d}; 2{/^$/d}" "$T/agy-doc.md" | cmp -s - "$D/AGENTS.md"'
check "rig_write_doctrine writes agy doctrine to a temp path" 'rig_write_doctrine "$T/agy-written.md" agy "$D" >/dev/null 2>&1 && cmp -s "$T/agy-written.md" "$T/agy-doc.md"'
mkdir -p "$T/no-core/host" && cp "$D/host/t3.md" "$T/no-core/host/t3.md"
check "missing AGENTS.md fails doctrine with overlays" '! rig_doctrine codex "$T/no-core" >/dev/null 2>&1'
check "missing AGENTS.md fails doctrine without overlays" '! rig_doctrine agy "$T/no-core" >/dev/null 2>&1'
check "missing AGENTS.md fails rig_write_doctrine" '! rig_write_doctrine "$T/no-core.md" agy "$T/no-core" >/dev/null 2>&1 && [ ! -e "$T/no-core.md" ]'
variant '.targets.codex.doctrine.overlay = "host/t3.md"'
check "a single-string overlay still reads" '[ "$(RIG_MANIFEST="$T/m.json" rig_overlays codex)" = "host/t3.md" ]'
check "a missing overlay fails the doctrine" 'variant ".targets.codex.doctrine.overlay += [\"host/none.md\"]"; ! RIG_MANIFEST="$T/m.json" rig_doctrine codex "$D" >/dev/null'
variant '.targets.agy.doctrine.overlay = ["host/none.md"]'
check "a missing overlay on agy fails the doctrine" '! RIG_MANIFEST="$T/m.json" rig_doctrine agy "$D" >/dev/null 2>&1'

if command -v agy >/dev/null 2>&1; then
  out=$(HOME="$T/home" timeout 30 agy plugin validate "$T/agy" 2>&1)
  check "agy plugin validate passes" 'grep -qE "\[ok\]|Validation passed" <<<"$out" && ! grep -qi "error" <<<"$out"'
else
  echo "SKIP: agy not installed, plugin validate not run"
fi

[ "$fails" -eq 0 ] && echo "all builder tests passed"; exit "$fails"
