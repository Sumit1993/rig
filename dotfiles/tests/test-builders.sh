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

# --- every target builds (side by side: each writes only its own dir)
bash "$D/build-codex-plugin.sh" "$T/codex" codex >/dev/null 2>"$T/err" &
bash "$D/build-agy-plugin.sh" "$T/agy" >/dev/null 2>&1 &
bash "$D/build-claude-plugin.sh" "$T/cw" claude-windows >/dev/null 2>&1 &
wait
check "codex builds $(head -c 300 "$T/err")" '[ -d "$T/codex/skills" ]'
check "agy builds" '[ -f "$T/agy/plugin.json" ]'
check "claude-windows builds" '[ -f "$T/cw/.claude-plugin/marketplace.json" ]'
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
check "codex matchers are Bash or Agent, but ready-limit also takes PowerShell and the PR tools" \
  'jq -e "[.hooks.PreToolUse[] | if any(.hooks[].command; test(\"ready-limit\\\\.sh\")) then (.hooks | length) == 1 and .matcher == \"Bash|PowerShell|mcp__.+__pull_request_create|mcp__.+__pull_request_update|mcp__.+__create_pull_request|mcp__.+__update_pull_request|mcp__.+__mark_pull_request_ready_for_review\" else .matcher == \"Bash\" or .matcher == \"Agent\" end] | all" "$T/codex/hooks/hooks.json" >/dev/null'
check "every codex hooks.json command has its script" \
  '[ -z "$(jq -r ".hooks[][].hooks[].command" "$T/codex/hooks/hooks.json" | sed -E "s#.*hooks/([^\"]+)\".*#\1#" | while read -r h; do [ -f "$T/codex/hooks/$h" ] || echo "$h"; done)" ]'
check "no agents cross to codex or agy" '[ ! -e "$T/codex/agents" ] && [ ! -e "$T/agy/agents" ]'
check "agy gets no hooks" '[ ! -e "$T/agy/hooks" ]'
check "claude-windows drops hill-climb" \
  '[ ! -e "$T/cw/plugins/rig/skills/hill-climb" ]'
check "no SKILL.md keeps a metadata.harnesses tag" '! grep -lE "^[[:space:]]+harnesses:" "$ROOT"/plugins/rig/skills/*/SKILL.md'

# --- the checks that fail a build (a manifest copy with one change each, all run side by side)
variant() { jq "$2" "$RIG_MANIFEST" > "$T/$1.json"; }
manifest() { variant "$1" "$2"; RIG_MANIFEST="$T/$1.json" bash -c ". \"$D/build-lib.sh\"; rig_check_manifest" 2>/dev/null; echo $? > "$T/$1.rc"; }
built() { variant "$1" "$3"; RIG_MANIFEST="$T/$1.json" bash "$D/build-$2-plugin.sh" "$T/$1" "$4" > /dev/null 2> "$T/$1.out"; }
manifest unlisted '.targets |= with_entries(.value.skills -= ["tweet"])' &
manifest unshipped '(.targets |= with_entries(.value.skills -= ["tweet"])) | .unshipped.skills.tweet = "test"' &
manifest nosuch '.targets.codex.skills += ["no-such-skill"]' &
manifest hooks '.targets.claude.hooks -= ["safe-stash.sh"] | .targets.codex.hooks -= ["safe-stash.sh"] | .unshipped.hooks["safe-stash.sh"] = "test"' &
built watcher codex '.targets.codex.skills -= ["pr-watcher"]' codex &
built meta codex '.targets.codex.runtime -= ["scripts/rig-meta.sh"]' codex &
built json codex '.targets.codex.runtime -= ["hooks/lib/json.sh"]' codex &
# every codex skill that names pr-watcher, each allowed to
ALLOW='.targets.codex.skills -= ["pr-watcher"] | .targets.codex.allow_refs = ([("hill-climb", "judge", "lane", "organizer", "rig-skill") | {key: ., value: {"pr-watcher": "test"}}] | from_entries)'
built allowed codex "$ALLOW" codex &
built unallowed codex "$ALLOW | del(.targets.codex.allow_refs.lane)" codex &
wait
rc() { cat "$T/$1.rc"; }
check "a skill in no target and not unshipped fails" '[ "$(rc unlisted)" != 0 ]'
check "the same skill under unshipped passes" '[ "$(rc unshipped)" = 0 ]'
check "a declared skill that does not exist fails" '[ "$(rc nosuch)" != 0 ]'
check "claude hooks must match hooks.json" '[ "$(rc hooks)" != 0 ]'
check "codex without pr-watcher fails closure (lane names it)" 'grep -q "skill:lane .*names skill pr-watcher" "$T/watcher.out"'
check "codex without rig-meta.sh fails closure" 'grep -q "uses scripts/rig-meta.sh" "$T/meta.out"'
check "codex without json.sh fails closure" 'grep -q "uses hooks/lib/json.sh" "$T/json.out"'
check "allow_refs entries let pointers at a skill the target lacks pass" '[ -d "$T/allowed/skills/lane" ] && ! grep -q "names skill" "$T/allowed.out"'
check "without its allow_refs entry that pointer fails the build" 'grep -q "skill:lane .*names skill pr-watcher" "$T/unallowed.out" && ! grep -q "skill:organizer" "$T/unallowed.out" && [ ! -d "$T/unallowed/skills" ]'

# --- shipped hooks run from the built Codex plugin, Codex payload shape
mkdir -p "$T/home" "$T/bin" "$T/repo"
git -C "$T/repo" init -q && git -C "$T/repo" remote add origin https://github.com/prismalens/sreforge.git
printf '#!/bin/bash\necho "chore(main): release 1.2.0"\n' > "$T/bin/gh"; chmod +x "$T/bin/gh"
payload() { jq -n --arg cwd "$T/repo" --arg cmd "$1" '{session_id: "s", transcript_path: null, cwd: $cwd,
  hook_event_name: "PreToolUse", model: "gpt-6.1-sol", turn_id: "t", tool_name: "Bash", tool_use_id: "c", tool_input: {command: $cmd}}'; }
run_built() { payload "$2" | HOME="$T/home" PATH="$T/bin:$PATH" CLAUDE_PLUGIN_ROOT="$T/codex" "$T/codex/hooks/$1" >/dev/null 2>&1; echo $?; }
check "built safe-stash blocks a bare git stash" '[ "$(run_built safe-stash.sh "git stash")" = 2 ]'
check "built safe-stash passes a named stash push" '[ "$(run_built safe-stash.sh "git stash push -u -m wip")" = 0 ]'

variant() { jq "$1" "$RIG_MANIFEST" > "$T/m.json"; }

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

# install.sh --check asks Codex which hooks are on; a fake codex answers here.
mkdir -p "$T/trust/bin" "$T/trust/inst/hooks"; echo '{"hooks":{}}' > "$T/trust/inst/hooks/hooks.json"
cat > "$T/trust/bin/codex" <<'FAKE'
#!/bin/bash
while IFS= read -r m; do case "$m" in
  *'"id":1'*) echo '{"id":1,"result":{}}' ;;
  *hooks/list*) [ -n "$REPLY_2" ] && echo "$REPLY_2"; [ -n "$REPLY_2" ] || exit 0 ;;
esac; done
FAKE
chmod +x "$T/trust/bin/codex"
trust() { # <trustStatus> <enabled>, or nothing for a codex that does not answer -> output and drift=<n>
  local r=""; [ $# -eq 0 ] || r='{"id":2,"result":{"data":[{"hooks":[{"pluginId":null,"trustStatus":"modified","enabled":true,"key":"other","command":"x"},{"pluginId":"rig@rig-local","trustStatus":"'$1'","enabled":'$2',"key":"k","command":"/p/hooks/safe-stash.sh"}]}]}}'
  ( eval "$(sed -n '/^codex_trust()/,/^}/p' "$D/install.sh")"; drift=0 CODEX_DIR="$T/trust"; export REPLY_2="$r"; PATH="$T/trust/bin:$PATH"; codex_trust "$T/trust/inst"; echo "drift=$drift" ) 2>&1
}
check "a trusted Codex hook is no drift" 'o=$(trust trusted true); grep -q "safe-stash.sh: trusted" <<<"$o" && grep -q "drift=0" <<<"$o"'
check "a Codex hook changed since its approval is drift" 'o=$(trust modified true); grep -q "DRIFT: hook safe-stash.sh: modified" <<<"$o" && grep -q "drift=1" <<<"$o"'
check "a Codex hook switched off is drift" 'trust trusted false | grep -q "drift=1"'
check "a Codex that does not answer is drift" 'trust | grep -q "drift=1"'

if command -v agy >/dev/null 2>&1; then
  out=$(HOME="$T/home" timeout 30 agy plugin validate "$T/agy" 2>&1)
  check "agy plugin validate passes" 'grep -qE "\[ok\]|Validation passed" <<<"$out" && ! grep -qi "error" <<<"$out"'
else
  echo "SKIP: agy not installed, plugin validate not run"
fi

[ "$fails" -eq 0 ] && echo "all builder tests passed"; exit "$fails"
