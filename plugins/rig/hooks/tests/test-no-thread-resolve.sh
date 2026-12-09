#!/bin/bash
# Regression suite for no-thread-resolve.sh (PreToolUse Bash).
# Blocks gh api calls executing resolveReviewThread; allows read queries, other mutations, and near misses.
set -u
. "$(dirname "$0")/shim.sh"
HOOK="$(cd "$(dirname "$0")/.." && pwd)/no-thread-resolve.sh"
fails=0
test_home=$(mktemp -d); test_bin=$(mktemp -d); noperl_bin=$(mktemp -d)
trap 'rm -rf "$test_home" "$test_bin" "$noperl_bin"' EXIT
# Private PATH of every system binary but mage (jq lives outside /usr/bin on Windows); noperl_bin also drops perl.
for d in /usr/local/bin /usr/bin /bin; do
  for f in "$d"/*; do
    n=${f##*/}
    case $n in mage|mage.*|jq|jq.*|*.dll) continue ;; esac
    shim_dir "$test_bin" "$f"
    case $n in perl|perl.*|perl5*) continue ;; esac
    shim_dir "$noperl_bin" "$f"
  done
done
shim_dir "$test_bin" "$(command -v jq)"; shim_dir "$noperl_bin" "$(command -v jq)"
require_shims "$test_bin" bash jq grep sed perl; require_shims "$noperl_bin" bash jq grep sed
run_hook() { HOME="$test_home" PATH="${HOOK_PATH:-$test_bin}" bash "$HOOK"; }

check() { # name expected_rc json [expected_stderr_lines]
  local name=$1 want=$2 json=$3 got err lines
  err=$(printf '%s' "$json" | run_hook 2>&1 >/dev/null)
  got=$?
  if [ "$got" != "$want" ]; then
    echo "FAIL: $name (want rc=$want, got rc=$got)"; fails=$((fails + 1))
    return
  fi
  if [ $# -ge 4 ]; then
    lines=$(grep -c . <<<"$err" || true)
    if [ "$lines" -ne "$4" ]; then
      echo "FAIL: $name (want $4 stderr line(s), got $lines)"; fails=$((fails + 1))
      return
    fi
  fi
  echo "PASS: $name"
}

check_cmd() { # name expected_rc cmd
  local name=$1 want=$2 cmd=$3 json
  json=$(jq -n --arg c "$cmd" '{"tool_name":"Bash","tool_input":{"command":$c}}')
  check "$name" "$want" "$json"
}

check_codex() { # name expected_rc cmd
  local name=$1 want=$2 cmd=$3 json
  json=$(jq -n --arg c "$cmd" '{
    session_id: "codex-sess-1",
    transcript_path: null,
    cwd: "/tmp",
    hook_event_name: "PreToolUse",
    model: "gpt-5-codex",
    permission_mode: "default",
    turn_id: "turn-1",
    tool_name: "Bash",
    tool_use_id: "call-1",
    tool_input: {command: $c}
  }')
  check "$name (Codex payload)" "$want" "$json"
}

echo "-- blocked: resolveReviewThread via gh api"
check_cmd "gh api graphql with resolveReviewThread query blocks" 2 \
  'gh api graphql -f query='\''mutation { resolveReviewThread(input: {threadId: "PRRT_1"}) { thread { isResolved } } }'\'''
check_cmd "gh api graphql with variable resolveReviewThread blocks" 2 \
  'gh api graphql -f query="mutation($id: ID!) { resolveReviewThread(input: {threadId: $id}) { thread { id } } }" -f id=PRRT_1'
check_cmd "gh api graphql with here-string mutation blocks" 2 \
  'cd repo && gh api graphql -F query=@- <<< '\''mutation { resolveReviewThread(input:{threadId:"x"}) { clientMutationId } }'\'''
check_cmd "gh api graphql with env prefix blocks" 2 \
  'GH_TOKEN=x gh api graphql -f query='\''mutation{resolveReviewThread(input:{threadId:"y"}){clientMutationId}}'\'''

echo "-- allowed: query reviewThreads, thread reply mutation, and near misses"
check_cmd "read query for reviewThreads passes" 0 \
  'gh api graphql -f query='\''{ repository(owner:"o",name:"r") { pullRequest(number:1) { reviewThreads(first:50) { nodes { isResolved } } } } }'\'''
check_cmd "addPullRequestReviewThreadReply mutation passes" 0 \
  'gh api graphql -f query='\''mutation { addPullRequestReviewThreadReply(input:{pullRequestReviewThreadId:"x", body:"Fixed in abc"}) { comment { id } } }'\'''
check_cmd "echo mentioning resolveReviewThread passes" 0 \
  'echo "the session never runs resolveReviewThread"'
check_cmd "gh pr view reviewThreads passes" 0 \
  'gh pr view 1 --json reviewThreads'
check_cmd "grep resolveReviewThread passes" 0 \
  'grep -rn resolveReviewThread plugins/'
check_cmd "unrelated command passes" 0 \
  'ls -la'

echo "-- allowed with stderr warning: junk stdin"
check "junk stdin does not block and emits one stderr line" 0 'junk' 1
check "empty payload does not block" 0 '{}'

echo "-- codex payload shape"
check_codex "codex payload with resolveReviewThread blocks" 2 \
  'gh api graphql -f query='\''mutation { resolveReviewThread(input: {threadId: "PRRT_1"}) { thread { isResolved } } }'\'''
check_codex "codex payload with read query passes" 0 \
  'gh api graphql -f query='\''{ repository(owner:"o",name:"r") { pullRequest(number:1) { reviewThreads(first:50) { nodes { isResolved } } } } }'\'''

echo "-- guard reporting: exits 2 with guard id when mage absent"
payload=$(jq -nc --arg c 'gh api graphql -f query="mutation { resolveReviewThread(input:{threadId: x }) { clientMutationId } }"' '{"tool_name":"Bash","tool_input":{"command":$c}}')
err=$(printf '%s' "$payload" | run_hook 2>&1 >/dev/null)
rc=$?
if [ "$rc" -eq 2 ] && grep -q '^mage:rig/guard/no-thread-resolve$' <<<"$err"; then
  echo "PASS: blocks with exit 2 and guard id on stderr when mage absent"
else
  echo "FAIL: guard report check failed (rc=$rc, err=$err)"; fails=$((fails + 1))
fi

echo "-- perl absent: a blocked command still exits 2"
HOOK_PATH=$noperl_bin check_cmd "resolveReviewThread via gh api graphql blocks without perl" 2 \
  'gh api graphql -f query='\''mutation { resolveReviewThread(input: {threadId: "PRRT_1"}) { thread { isResolved } } }'\'''
HOOK_PATH=$noperl_bin check_cmd "prose mention without gh api passes without perl" 0 'git commit -qam "never resolveReviewThread"'

# The mutation reaches gh through a heredoc, a variable or an env wrapper; a mutation that only quotes the word passes.
for c in "q='mutation{resolveReviewThread(input:{threadId:\"x\"}){clientMutationId}}'; gh api graphql -f query=\"\$q\"" \
  $'gh api graphql -F query=@- <<EOF\nmutation { resolveReviewThread(input:{threadId:"x"}) { clientMutationId } }\nEOF' \
  "env GH_HOST=x gh api graphql -f query='mutation{resolveReviewThread(input:{threadId:\"x\"}){clientMutationId}}'"; do
  rc=0; printf '%s' "$(jq -nc --arg c "$c" '{tool_name:"Bash",tool_input:{command:$c}}')" | run_hook >/dev/null 2>&1 || rc=$?
  if [ "$rc" -eq 2 ]; then echo "PASS: indirect mutation blocked: ${c:0:40}"; else echo "FAIL: indirect mutation passed (rc=$rc): $c"; fails=$((fails + 1)); fi
done
# Fail closed: a graphql call that only names the mutation is blocked too; other flags and GraphQL comments do not hide it.
for c in "gh api graphql -f query='mutation{addComment(input:{subjectId:\"x\",body:\"we never resolveReviewThread\"}){clientMutationId}}'" \
  "gh api -X POST graphql -f query='mutation{resolveReviewThread(input:{threadId:\"x\"}){clientMutationId}}'" \
  $'gh api graphql -f query=\'mutation{resolveReviewThread # note\n(input:{threadId:"x"}){clientMutationId}}\''; do
  rc=0; printf '%s' "$(jq -nc --arg c "$c" '{tool_name:"Bash",tool_input:{command:$c}}')" | run_hook >/dev/null 2>&1 || rc=$?
  if [ "$rc" -eq 2 ]; then echo "PASS: graphql naming the mutation blocked: ${c:0:40}"; else echo "FAIL: graphql naming the mutation passed (rc=$rc): $c"; fails=$((fails + 1)); fi
done
# Prose that names the mutation next to an unrelated gh api call must pass.
for c in 'git commit -qam "the read before resolveReviewThread" && gh api repos/o/r/pulls/1/comments' \
  'gh api repos/o/r/issues/1/comments -f body="we never call resolveReviewThread"'; do
  rc=0; printf '%s' "$(jq -nc --arg c "$c" '{tool_name:"Bash",tool_input:{command:$c}}')" | run_hook >/dev/null 2>&1 || rc=$?
  if [ "$rc" -eq 0 ]; then echo "PASS: prose mention passes: ${c:0:40}"; else echo "FAIL: prose mention blocked (rc=$rc): $c"; fails=$((fails + 1)); fi
done
[ "$fails" -eq 0 ] && echo && echo "all no-thread-resolve hook tests passed"
exit "$fails"
