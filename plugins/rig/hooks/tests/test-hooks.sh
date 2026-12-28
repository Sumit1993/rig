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
printf '#!/bin/bash\n[ ! -e "%s/down" ] && cat "%s/card/$3" 2>/dev/null\n' "$T" "$T" > "$bin/backlog"; printf '@bash "%%~dp0backlog" %%*\r\n' > "$bin/backlog.cmd"; chmod +x "$bin/backlog"; mkdir "$T/card" "$T/plan/backlog/decisions"
card() { jq -nc --arg i "$1" --arg t "$2" --arg d "${4:-d}" --argjson x "$3" '{task:({id:$i,title:$t,status:"x",description:$d} + $x)}' > "$T/card/$1"; }
rule() { jq -nc --arg i "$1" --arg t "$2" '{decision:{id:$i,title:"r",status:"accepted",content:("## Decision\nNever " + $t + ".")}}' > "$T/card/$1"; echo "$2" > "$T/plan/backlog/decisions/$1.md"; }
says() { # name want event source prompt [repo]
  local out=$(jq -nc --arg e "$3" --arg s "$4" --arg p "$5" --arg i "${SID:-session-1}" --arg d "$(win "$T/${6:-c}")" '{hook_event_name:$e,source:$s,prompt:$p,cwd:$d,session_id:$i}' | bash "$HOOKS/card-context.sh" | tr -d '\r')
  local got=$(grep -oE '^# PL-1[0-9.]* - [A-Za-z]+|(^Restriction, decision-.|reworded): [^A-Z]{0,6}Never [a-z]+|^(MISSING|BLOCKED|HELD)|mentions a hold|loop back' <<<"$out" | sed 's/.*Never /Never /' | paste -sd' ' -)
  if [ "$got" = "$2" ] && [ ${#out} -le 5000 ]; then echo "PASS: card-context: $1"; else echo "FAIL: card-context: $1 (got: $got, ${#out} characters)"; fails=$((fails + 1)); fi
}
card PL-1 top '{"parentTaskId":"PL-1.1","decisions":["decision-1"],"decisionNotices":[{"decisionId":"decision-1","status":"superseded","activeSuccessorId":"decision-3"}]}'; card PL-1.1 one '{"parentTaskId":"PL-1","decisions":["decision-2"],"labels":["paused"],"readiness":{"blockingDependencies":["PL-7"]}}'; rule decision-2 blue; rule decision-3 new; says "a blocked, paused child with its own and parent rulings; a loop ends" "# PL-1.1 - one BLOCKED loop back HELD Never new Never blue" UserPromptSubmit "" "You are a lane. Card pl-1.1, not PL-9"; says "once" "" UserPromptSubmit "" "PL-1.1 again"
rule decision-2 green; says "a reworded decision shows its new words, unasked" "# PL-1.1 - one Never green Never green" UserPromptSubmit "" "go on"; rm "$T/card/decision-2"; rule decision-4 x; says "a missing ruling is said" "# PL-1.1 - one MISSING" UserPromptSubmit "" "go on"; card PL-1.1 two '{"decisions":["decision-3"],"implementationNotes":"Parked. The work is not parked now."}' "$(printf 'n. %.0s' {1..4000})"; says "after a compaction: whole, within size, a lifted hold left out" "# PL-1.1 - two Never new" SessionStart compact ""; card PL-1.1 two '{"implementationNotes":"Parked until Friday."}'; says "a standing hold is quoted as text" "# PL-1.1 - two mentions a hold" SessionStart compact ""
card PL-13 up '{"implementationNotes":"Parked by the operator."}'; card PL-12 kid '{"parentTaskId":"PL-13","decisions":["decision-4"]}'; card PL-14 side '{}'; kid="# PL-12 - kid mentions a hold Never x"; SID=session-2 says "a casual mention owns nothing" "# PL-14 - side" UserPromptSubmit "" "is PL-14 done?"; SID=session-2 says "so nothing comes back" "" SessionStart compact ""; SID=session-2 says "a later assignment" "$kid" UserPromptSubmit "" "lane — PL-12"; SID=session-2 says "a later mention is only shown" "# PL-14 - side" UserPromptSubmit "" "fix PL-14"; rule decision-4 y; SID=session-2 says "and its changed ruling arrives unasked" "# PL-12 - kid Never y Never y" UserPromptSubmit "" "go on"; rule decision-4 x; SID=session-2 says "and again" "# PL-12 - kid Never x Never x" UserPromptSubmit "" "go on"; SID=session-2 says "and returns after compaction" "$kid" SessionStart compact ""; touch "$T/down"; SID=session-2 says "an unreadable own card is said" "# PL-12 - UNREADABLE" SessionStart compact ""; SID=session-2 says "once" "" UserPromptSubmit "" "go on"; rm "$T/down"; SID=session-2 says "and restored" "$kid" UserPromptSubmit "" "go on"
SID=session-3 says "a missing assignment is said" "# PL-15 - UNREADABLE" UserPromptSubmit "" "lane. Card PL-15"; card PL-15 late '{}'; SID=session-3 says "and arrives once it exists" "# PL-15 - late" UserPromptSubmit "" "go on"; SID=session-4 says "a side card" "# PL-14 - side # PL-12 - kid mentions a hold" UserPromptSubmit "" "PL-14 PL-12"; SID=session-4 says "promoted, gets its restrictions" "$kid" UserPromptSubmit "" "PL-12"; SID=session-4 says "the first keeps the thread" "# PL-14 - side" SessionStart compact ""; says "no board" "" UserPromptSubmit "" "PL-1" none
grep -rqE 'one|two|blue|green' "$T/ctx/state" && { echo "FAIL: card-context keeps card text"; fails=$((fails + 1)); }

# Every hook script is registered, exists, runs, and survives input it cannot read.
wired=$(jq -r '.hooks[][].hooks[].command' "$HOOKS/hooks.json" | tr -d '\r"' | sed -E 's#.*/([^/ ]+\.sh).*#\1#' | sort -u)
[ "$wired" = "$(cd "$HOOKS" && ls ./*.sh | sed 's#^\./##' | sort)" ] && echo "PASS: hooks.json names every hook" || { echo "FAIL: hooks.json and the hook scripts differ"; fails=$((fails + 1)); }
for h in $wired; do
  [ -x "$HOOKS/$h" ] || { echo "FAIL: $h is not executable"; fails=$((fails + 1)); }
  send "${h%.sh}: unreadable input" "${h%.sh}" 0 junk
done
[ "$fails" -eq 0 ] && echo "all hook tests passed"
exit "$fails"
