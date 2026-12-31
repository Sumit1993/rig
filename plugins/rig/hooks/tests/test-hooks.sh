#!/bin/bash
# The hooks check the PR limit, let ordinary commands through, and are wired in hooks.json.
set -u
HOOKS="$(cd "$(dirname "$0")/.." && pwd)"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
fails=0 bin=$T/bin
mkdir -p "$bin" "$T/home" "$T/ctx/r" "$T/ctx/bad" "$T/ctx/none"
printf '#!/bin/sh\nexit 0\n' > "$bin/mage"
cat > "$bin/gh" <<'GH'
#!/bin/bash
[ -n "${FAKE_FAIL:-}" ] && exit 1
while [ $# -gt 0 ]; do [ "$1" = --jq ] && filter=$2; shift; done
jq -r "$filter" "$PRS" | tr -d '\r'
GH
chmod +x "$bin"/*
for r in r bad none; do git init -q "$T/$r" && git -C "$T/$r" remote add origin "https://github.com/o/$r.git"; done
echo '{"ready_prs": 2, "limited_types": ["feat"]}' > "$T/ctx/r/flow.json"
echo 'not json' > "$T/ctx/bad/flow.json"
pr() { echo "{\"number\":$1,\"title\":\"$2\",\"isDraft\":$3,\"headRefName\":\"b$1\",\"author\":{\"login\":\"x\",\"is_bot\":false}}"; }
echo "[$(pr 1 'feat: a' false),$(pr 2 'feat: b' false),$(pr 3 'fix: c' false),$(pr 7 'fix: d' true),$(pr 8 'feat: e' true)]" > "$T/full.json"
echo "[$(pr 1 'feat: a' false),$(pr 3 'fix: c' false),$(pr 8 'feat: e' true)]" > "$T/room.json"
export PRS=$T/full.json AI_CONTEXT_ROOT=$T/ctx HOME=$T/home PATH="$bin:$PATH"

send() { # name hook want payload
  local got; printf '%s' "$4" | bash "$HOOKS/$2.sh" >/dev/null 2>&1; got=$?
  if [ "$got" = "$3" ]; then echo "PASS: $1"; else echo "FAIL: $1 (want $3, got $got)"; fails=$((fails + 1)); fi
}
cmd() { send "$1: $3" "$1" "$2" "$(jq -nc --arg c "$3" --arg d "$T/${4:-r}" '{tool_name:"Bash",cwd:$d,tool_input:{command:$c}}')"; }

each() { local hook=$1 want=$2 c; shift 2; for c in "$@"; do cmd "$hook" "$want" "$c"; done; } # hook want command...
each ready-limit 2 'gh pr create --title "feat: x" --body y' 'gh pr create --fill' 'gh pr ready 8'
each ready-limit 0 'gh pr create --draft --title "feat: x" --body y' 'gh pr create --title "fix: x" --body y' 'gh pr ready 7'
cmd ready-limit 0 'gh pr create --title "feat: x" --body y' none
cmd ready-limit 2 'gh pr create --title "fix: x" --body y' bad
send "ready-limit: a PR tool" ready-limit 2 "$(jq -nc --arg d "$T/r" '{tool_name:"mcp__a__pull_request_create",cwd:$d,tool_input:{title:"feat: x"}}')"
PRS=$T/room.json cmd ready-limit 0 'gh pr ready 8'
FAKE_FAIL=1 cmd ready-limit 2 'gh pr create --title "feat: x" --body y'

jq -e '.hooks | keys == ["PreToolUse"]' "$HOOKS/hooks.json" >/dev/null || { echo "FAIL: unexpected hook event"; fails=$((fails + 1)); }

# Every hook script is registered, exists, runs, and survives input it cannot read.
wired=$(jq -r '.hooks[][].hooks[].command' "$HOOKS/hooks.json" | tr -d '\r"' | sed -E 's#.*/([^/ ]+\.sh).*#\1#' | sort -u)
[ "$wired" = "$(cd "$HOOKS" && ls ./*.sh | sed 's#^\./##' | sort)" ] && echo "PASS: hooks.json names every hook" || { echo "FAIL: hooks.json and the hook scripts differ"; fails=$((fails + 1)); }
for h in $wired; do
  [ -x "$HOOKS/$h" ] || { echo "FAIL: $h is not executable"; fails=$((fails + 1)); }
  send "${h%.sh}: unreadable input" "${h%.sh}" 0 junk
done
exit "$fails"
