#!/bin/bash
# The guards refuse what could lose work or pass the PR limit, let ordinary commands through, and are wired in hooks.json.
set -u
HOOKS="$(cd "$(dirname "$0")/.." && pwd)"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
fails=0 bin=$T/bin
mkdir -p "$bin" "$T/home" "$T/ctx/r" "$T/ctx/bad"
printf '#!/bin/sh\nexit 0\n' > "$bin/mage"
cat > "$bin/gh" <<'GH'
#!/bin/bash
[ -n "${FAKE_FAIL:-}" ] && exit 1
while [ $# -gt 0 ]; do [ "$1" = --jq ] && filter=$2; shift; done
jq -r "$filter" "$PRS" | tr -d '\r'
GH
chmod +x "$bin"/*
for r in r bad none c; do git init -q "$T/$r" && git -C "$T/$r" remote add origin "https://github.com/o/$r.git"; done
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

cmd safe-stash 2 'git stash'
cmd safe-stash 2 'git status && git stash pop'
cmd safe-stash 2 'git -C /x stash push -u'
cmd safe-stash 0 'git stash push -u -m "tag"'
cmd safe-stash 0 'git commit -m "do not git stash pop"'

m='mutation{resolveReviewThread(input:{threadId:"x"}){clientMutationId}}'
cmd no-thread-resolve 2 "gh api graphql -f query='$m'"
cmd no-thread-resolve 2 "gh api graphql -F query=@- <<EOF"$'\n'"$m"$'\nEOF'
cmd no-thread-resolve 0 'git commit -m "never resolveReviewThread" && gh api repos/o/r/pulls/1/comments'

cmd ready-limit 2 'gh pr create --title "feat: x" --body y'
cmd ready-limit 2 'gh pr create --fill'
cmd ready-limit 2 'gh pr ready 8'
cmd ready-limit 0 'gh pr create --draft --title "feat: x" --body y'
cmd ready-limit 0 'gh pr create --title "fix: x" --body y'
cmd ready-limit 0 'gh pr ready 7'
cmd ready-limit 0 'gh pr create --title "feat: x" --body y' none
cmd ready-limit 2 'gh pr create --title "fix: x" --body y' bad
send "ready-limit: a PR tool" ready-limit 2 "$(jq -nc --arg d "$T/r" '{tool_name:"mcp__a__pull_request_create",cwd:$d,tool_input:{title:"feat: x"}}')"
PRS=$T/room.json cmd ready-limit 0 'gh pr ready 8'
FAKE_FAIL=1 cmd ready-limit 2 'gh pr create --title "feat: x" --body y'

launch() { send "model-reason: $1" model-reason "$2" "$(jq -nc --argjson i "$3" '{tool_name:"mcp__a__t3_thread_launch",tool_input:$i}')"; }
launch "no model" 2 '{"message":"x"}'
launch "Opus, no reason" 2 '{"message":"x","modelSelection":{"model":"claude-opus-5-6"}}'
launch "Opus with a reason" 0 '{"message":"Opus because: new screen","modelSelection":{"model":"claude-opus-5-6"}}'
echo best > "$T/ctx/models"; launch "quiet at best" 0 '{"message":"x"}'; rm "$T/ctx/models"

win() { cygpath -m "$1" 2>/dev/null || echo "$1"; } # the hook's Python reads native paths
mkdir -p "$T/plan/backlog" "$T/ctx/c"; echo 'task_prefix: "PL"' > "$T/plan/backlog/config.yml"; echo "{\"plan\":\"$(win "$T/plan")\"}" > "$T/ctx/c/flow.json"
printf '#!/bin/bash\n[ ! -e "%s/down" ] || exit 1\ncase "$1 $3" in "task PL-1") echo "# PL-1 - $(cat "%s/title")"; echo "Decisions: decision-2";; "decision decision-2") echo blue;; *) exit 1;; esac\n' "$T" "$T" > "$bin/backlog"
printf '@bash "%%~dp0backlog" %%*\r\n' > "$bin/backlog.cmd"; chmod +x "$bin/backlog"; echo one > "$T/title"
says() { # name want event source prompt [repo]
  local got=$(jq -nc --arg e "$3" --arg s "$4" --arg p "$5" --arg d "$(win "$T/${6:-c}")" '{hook_event_name:$e,source:$s,prompt:$p,cwd:$d,session_id:"session-1"}' | bash "$HOOKS/card-context.sh" | tr -d '\r' | grep -xE '# PL-1.*|# blue' | paste -sd' ' -)
  if [ "$got" = "$2" ]; then echo "PASS: card-context: $1"; else echo "FAIL: card-context: $1 (got: $got)"; fails=$((fails + 1)); fi
}
says "a card and its decision" "# PL-1 - one # blue" UserPromptSubmit "" "You are a lane. Card pl-1, not PL-9"
says "once" "" UserPromptSubmit "" "PL-1 again"
echo two > "$T/title"; says "again when it changed" "# PL-1 - two # blue" UserPromptSubmit "" "PL-1"
says "own card after a compaction" "# PL-1 - two # blue" SessionStart compact ""
touch "$T/down"; says "board down" "" SessionStart compact ""; rm "$T/down"
says "no board" "" UserPromptSubmit "" "PL-1" none
grep -rqE 'one|two|blue' "$T/ctx/state" && { echo "FAIL: card-context keeps card text"; fails=$((fails + 1)); }

# Every hook script is registered, exists, runs, and survives input it cannot read.
wired=$(jq -r '.hooks[][].hooks[].command' "$HOOKS/hooks.json" | tr -d '\r"' | sed -E 's#.*/([^/ ]+\.sh).*#\1#' | sort -u)
[ "$wired" = "$(cd "$HOOKS" && ls ./*.sh | sed 's#^\./##' | sort)" ] && echo "PASS: hooks.json names every hook" || { echo "FAIL: hooks.json and the hook scripts differ"; fails=$((fails + 1)); }
for h in $wired; do
  [ -x "$HOOKS/$h" ] || { echo "FAIL: $h is not executable"; fails=$((fails + 1)); }
  send "${h%.sh}: unreadable input" "${h%.sh}" 0 junk
done
[ "$fails" -eq 0 ] && echo "all hook tests passed"
exit "$fails"
