#!/bin/bash
# The guards refuse what could lose work or pass the PR limit, let ordinary commands through, and are wired in hooks.json.
set -u
HOOKS="$(cd "$(dirname "$0")/.." && pwd)"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
fails=0 bin=$T/bin
mkdir -p "$bin" "$T/home" "$T/ctx/r" "$T/ctx/bad" "$T/ctx/lost" "$T/ctx/none"
printf '#!/bin/sh\nexit 0\n' > "$bin/mage"
cat > "$bin/gh" <<'GH'
#!/bin/bash
[ -n "${FAKE_FAIL:-}" ] && exit 1
while [ $# -gt 0 ]; do [ "$1" = --jq ] && filter=$2; shift; done
jq -r "$filter" "$PRS" | tr -d '\r'
GH
chmod +x "$bin"/*
for r in r bad none c lost; do git init -q "$T/$r" && git -C "$T/$r" remote add origin "https://github.com/o/$r.git"; done
echo '{"ready_prs": 2, "limited_types": ["feat"]}' > "$T/ctx/r/flow.json"
echo '{"plan":"/no/board"}' > "$T/ctx/lost/flow.json"; echo 'not json' > "$T/ctx/bad/flow.json"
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
each safe-stash 2 'git stash' 'git status && git stash pop' 'git -C /x stash push -u'
each safe-stash 0 'git stash push -u -m "tag"' 'git commit -m "do not git stash pop"'

m='mutation{resolveReviewThread(input:{threadId:"x"}){clientMutationId}}'
each no-thread-resolve 2 "gh api graphql -f query='$m'" "gh api graphql -F query=@- <<EOF"$'\n'"$m"$'\nEOF'
each no-thread-resolve 0 'git commit -m "never resolveReviewThread" && gh api repos/o/r/pulls/1/comments'

each ready-limit 2 'gh pr create --title "feat: x" --body y' 'gh pr create --fill' 'gh pr ready 8'
each ready-limit 0 'gh pr create --draft --title "feat: x" --body y' 'gh pr create --title "fix: x" --body y' 'gh pr ready 7'
cmd ready-limit 0 'gh pr create --title "feat: x" --body y' none
cmd ready-limit 2 'gh pr create --title "fix: x" --body y' bad
send "ready-limit: a PR tool" ready-limit 2 "$(jq -nc --arg d "$T/r" '{tool_name:"mcp__a__pull_request_create",cwd:$d,tool_input:{title:"feat: x"}}')"
PRS=$T/room.json cmd ready-limit 0 'gh pr ready 8'
FAKE_FAIL=1 cmd ready-limit 2 'gh pr create --title "feat: x" --body y'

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
touch -d "40 days ago" "$T/ctx/state/rig/cards/"*.json; SID=session-5 says "a new session after 40 days" "" UserPromptSubmit "" "hello"; SID=session-3 says "an idle thread keeps its assignment" "# PL-15 - late" SessionStart compact ""
grep -rqE 'one|two|blue|green' "$T/ctx/state" && { echo "FAIL: card-context keeps card text"; fails=$((fails + 1)); }

go() { # name, what the refusal says ("" when it may go), tool, input [repo, session]
  local got rc; got=$(jq -nc --arg t "mcp__t3-code__$3" --argjson i "$4" --arg d "$(win "$T/${5:-c}")" --arg s "${6:-session-9}" '{tool_name:$t,tool_input:$i,cwd:$d,session_id:$s}' | bash "$HOOKS/dispatch.sh" 2>&1 >/dev/null); rc=$?
  if { [ -z "$2" ] && [ "$rc$got" = 0 ]; } || { [ -n "$2" ] && [ "$rc" = 2 ] && grep -qE "$2" <<<"$got"; }; then echo "PASS: dispatch: $1"; else echo "FAIL: dispatch: $1 (got $rc: $got)"; fails=$((fails + 1)); fi
}
ask() { jq -nc --arg m "$1" --arg e "$2" --arg t "$3" '{task:$t,target:{model:$m,options:(if $m|test("gpt") then [{id:"reasoningEffort",value:$e}] else {effort:$e} end)}}'; }
lane() { jq -nc --arg k "$1" --arg t "$2" --argjson x "${3:-{\}}" '{clientRequestId:$k,message:$t,modelSelection:{model:"claude-sonnet-5-6",options:{effort:"medium"}}} + $x'; }
d=delegate_task; go "counting needs no agent" "deterministic" $d "$(ask claude-opus-5-6 high 'Task: lookup. Count files. Opus because: simple counting')"; go "nor passes undeclared" "Task: <kind>" $d "$(ask claude-opus-5-6 high 'Count files. Opus because: simple counting')"; go "no complex build on Luna" "goes to sonnet" $d "$(ask gpt-6-luna medium 'Task: build. Implement a complex concurrency change')"; go "nor called a lookup" "starts with" $d "$(ask gpt-6-luna medium 'Task: lookup. Implement a complex concurrency change')"; go "no high lookup" "runs at medium, not high" $d "$(ask gpt-6-luna high 'Task: lookup. Find the caller')"
go "no model" "No model is named" $d '{"task":"x"}'; go "Opus, no reason" "Opus because" $d "$(ask claude-opus-5-6 medium 'Task: hard-bug')"; echo best > "$T/ctx/models"; go "quiet at best" "" $d '{"task":"x"}'; rm "$T/ctx/models"
go "Helium lookup" "" $d '{"task":"Task: lookup. Find the caller","target":{"model":"gemini-helium","options":{"thought_level":"medium"}}}'; go "Astra coordinates" "" $d "$(ask gpt-6.3-astra medium 'Task: coordinate. Route the cards')"; go "research on Sol" "" $d "$(ask gpt-6.2-sol medium 'Task: research. Compare the queues')"; go "a hard bug on Opus" "" $d "$(ask claude-opus-5-6 high $'Task: hard-bug\nOpus because: a race\nHigh because: stalled at medium')"; go "the operator's pick" "" $d "$(ask claude-opus-5-6 high 'Task: lookup. Operator chose: Opus, "use opus". Find it')"; mkdir "$T/broken"; printf '#!/bin/sh\necho "no table" >&2; exit 1\n' > "$T/broken/python3"; chmod +x "$T/broken/python3"; PATH="$T/broken:$PATH" go "a broken guard launches nothing" "failed.*no table" $d "$(ask gpt-6-luna medium 'Task: lookup. Find it')"; PATH="$T/broken:$PATH" go "but a message goes" "" t3_thread_send '{"threadId":"x"}'; go "a named fallback" "" $d "$(ask claude-opus-5-6 medium $'Task: fix\nFallback because: Sonnet is out of quota\nOpus because: fallback')"
org=t3-thread://v2/11111111-2222-3333-4444-555555555555/mcp:launch:ccccddddeeee; b=$'lane. Card PL-20.\nTask: build\nOrganizer: '"$org"; l=t3_thread_launch; k=lane-c-PL; card PL-20 a '{"isReady":true}'
mkdir "$T/ctx/to"; echo '{"models":"saving"}' > "$T/ctx/to/flow.json"; echo '{"models":"best"}' > "$T/ctx/none/flow.json"; o=$'Task: plan\nOpus because: x'; go "the destination's level counts" "runs at medium, not high" $d "$(ask claude-opus-5-6 high "$o"$'\nProject: o/to')" none; go "not only the caller's" "" $d "$(ask claude-opus-5-6 high "$o")" none; go "nor its best elsewhere" "No model" $d '{"task":"Project: other"}' none; rm "$T/ctx/none/flow.json"
go "a lane names its card" "name the lane's card" $l "$(lane x $'lane.\nTask: build' '{"projectId":"p","environmentId":"e"}')"; go "another repository has no board" "" $l "$(lane x $'lane.\nTask: build\nProject: o/none')"; go "nor this one" "" $l "$(lane x $'lane.\nTask: build')" none; go "a lost board stops a lane" "could not be checked" $l "$(lane x "$b")" lost; go "and no reader" "" $d "$(ask gpt-6-luna medium 'Task: lookup. Find it')" lost
card PL-21 a '{"isReady":true,"parentTaskId":"PL-22"}'; card PL-22 up '{"labels":["on-hold"],"readiness":{"blockingDependencies":["PL-22.1"]}}'; go "a held parent" "PL-22 is held: on-hold" $l "$(lane $k-21-1 "${b/20/21}")"; card PL-22 up '{"labels":["household"]}'; go "and lifted" "" $l "$(lane $k-21-1 "${b/20/21}")"; card PL-23 a '{"readiness":{"missingDependencies":["PL-9"]}}'; go "a missing dependency" "waits for PL-9" $l "$(lane $k-23-1 "${b/20/23}")"; go "a missing card" "could not be read" $l "$(lane $k-29-1 "${b/20/29}")"; go "a delegate respects a missing dependency" "waits for PL-9" $d "$(ask claude-sonnet-5-6 medium "${b/20/23}")"
go "its first key" "clientRequestId $k-20-1," $l "$(lane x "$b")"; for i in 1 2 3; do go "launch $i at once" "" $l "$(lane $k-20-1 "$b")" & done; wait; go "a second wake" "already launched as $k-20-1" $l "$(lane other "$b")"; go "a claim without an end" "already launched" $l "$(lane $k-20-2 "$b"$'\n'"Takes over: $k-20-1 is quiet")"; go "after it failed" "" $l "$(lane $k-20-2 "$b"$'\n'"Takes over: $k-20-1 failed")"; go "the old key is spent" "already launched as $k-20-2" $l "$(lane $k-20-1 "$b")"; go "a delegate shares its lane's card" "" $d "$(ask claude-sonnet-5-6 medium "$b")"
card PL-24 a "{\"isReady\":false,\"references\":[\"$org\"]}"; go "a live owner" "write to that thread" $l "$(lane $k-24-1 "${b/20/24}")"; go "an ended one" "" $l "$(lane $k-24-1 "${b/20/24}"$'\n'"Takes over: $org cancelled")"
says "a brief" "" UserPromptSubmit "" "lane. Organizer: [Org thread]($org)" none; tell() { go "$1" "$2" t3_thread_send "$(jq -nc --arg m "$3" --arg t "${4:-mcp:launch:ccccddddeeee}" '{threadId:$t,message:$m}')" none session-1; }
tell "progress stays on the card" "goes to the watcher" "CI is red, retrying"; tell "ask the operator directly" "Ask the operator directly" "Operator, release: approve?"; tell "a blocker goes" "" "Blocker, npm token: it expired"; tell "once" "Suppressed" "Blocker, npm token: still"; tell "another matter goes" "" "Handoff: PR"; tell "so does the watcher" "" "CI is red" thread:project:1:2; says "a CI wake" "" UserPromptSubmit "" "Update on pull request #1 (x)" none; tell "changes nothing" "Suppressed" "Blocker, npm token: still"; says "the organizer answers" "" UserPromptSubmit "" '[T3 Code: the agent in T3 thread "mcp:launch:ccccddddeeee" sent this message, not the user.] ok' none; tell "and it may be raised again" "" "Blocker, npm token: still"

# Every hook script is registered, exists, runs, and survives input it cannot read.
wired=$(jq -r '.hooks[][].hooks[].command' "$HOOKS/hooks.json" | tr -d '\r"' | sed -E 's#.*/([^/ ]+\.sh).*#\1#' | sort -u)
[ "$wired" = "$(cd "$HOOKS" && ls ./*.sh | sed 's#^\./##' | sort)" ] && echo "PASS: hooks.json names every hook" || { echo "FAIL: hooks.json and the hook scripts differ"; fails=$((fails + 1)); }
for h in $wired; do
  [ -x "$HOOKS/$h" ] || { echo "FAIL: $h is not executable"; fails=$((fails + 1)); }
  send "${h%.sh}: unreadable input" "${h%.sh}" 0 junk
done
exit "$fails"
