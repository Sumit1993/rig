#!/bin/bash
# Regression suite for ready-limit.sh (PreToolUse). Refuses one ready PR past flow.json's ready_prs.
# gh is a fake: it logs its arguments and prints FAKE_PRS, or runs the hook's own --jq over FAKE_JSON.
set -u
. "$(dirname "$0")/shim.sh"
HOOK="${READY_LIMIT_HOOK:-$(cd "$(dirname "$0")/.." && pwd)/ready-limit.sh}"
n=0
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
bin=$tmp/bin; mkdir -p "$bin" "$tmp/home" "$tmp/out" "$tmp/ctx/r" "$tmp/ctx/s" "$tmp/ctx/nolimit" "$tmp/ctx/bad"{1..4}
shim_dir "$bin" "$(command -v jq)"
cat > "$bin/gh" <<'GH'
#!/bin/bash
echo "$*" >> "$GH_LOG"
[ -n "${FAKE_FAIL:-}" ] && { echo "HTTP 500" >&2; exit 1; }
filter='' fields=''
while [ $# -gt 0 ]; do
  case $1 in --jq|-q) filter=$2; shift ;; --jq=*) filter=${1#*=} ;; --json) fields=$2; shift ;; --json=*) fields=${1#*=} ;; esac
  shift
done
if [ -n "${FAKE_JSON:-}" ]; then
  # Like real gh, hand the filter only the fields --json asked for.
  jq "map({$fields})" "$FAKE_JSON" | jq -r "$filter" | tr -d '\r'
else
  for n in ${FAKE_PRS:-}; do echo "$n"; done
fi
GH
chmod +x "$bin/gh"; require_shims "$bin" jq gh
for r in r s nolimit none bad{1..4}; do
  git init -q "$tmp/repo-$r" && git -C "$tmp/repo-$r" remote add origin "https://github.com/o/$r.git" || { echo "FAIL: git setup"; exit 1; }
done
echo '{"ready_prs": 2}' > "$tmp/ctx/r/flow.json"
echo '{"ready_prs": 5}' > "$tmp/ctx/s/flow.json"
echo '{"build_lanes": 1}' > "$tmp/ctx/nolimit/flow.json"

run_hook() { GH_LOG="$log" AI_CONTEXT_ROOT="$tmp/ctx" HOME="$tmp/home" PATH="$bin:$PATH" bash "$HOOK"; }
wanted() { [[ $1 =~ ${ONLY:-.} ]]; } # ONLY=<regex> runs a subset
# Each case is a background job with its own gh log and result file, JOBS at a time; results print in order at the end.
one_case() { # name expected_rc payload [log assertion]
  local got err; : > "$log"
  err=$(printf '%s' "$3" | run_hook 2>&1 >/dev/null); got=$?
  if [ "$got" != "$2" ]; then echo "FAIL: $1 (want rc=$2, got rc=$got) $err"
  elif [ "$2" = 2 ] && [ -z "$err" ]; then echo "FAIL: $1 (refused with no message)"
  else echo "PASS: $1"; fi
  [ -z "${4:-}" ] || "$4"
}
check() { # name expected_rc payload [log assertion]
  wanted "$1" || return 0
  n=$((n + 1)); local f; f=$tmp/out/$((1000 + n))
  log=$f.log one_case "$@" > "$f" &
  ((n % ${JOBS:-8})) || wait
}
section() { n=$((n + 1)); echo "$*" > "$tmp/out/$((1000 + n))"; }
no_gh_call() { if [ -s "$log" ]; then echo "FAIL: unrelated command called gh"; else echo "PASS: unrelated command makes no gh call"; fi; }
one_list_call() {
  if [ "$(grep -c . "$log")" = 1 ] && grep -q '^pr list .*-R o/r' "$log" && grep -q -- '--state open' "$log"; then
    echo "PASS: counts with one gh pr list on the repo"
  else echo "FAIL: gh calls were: $(cat "$log")"; fi
}
bash_json() { jq -nc --arg c "$1" --arg d "$tmp/repo-${2:-r}" --arg t "${3:-Bash}" '{tool_name:$t,cwd:$d,tool_input:{command:$c}}'; }
mcp_json() { jq -nc --arg t "$1" --arg d "$tmp/repo-${3:-r}" --argjson i "$2" '{tool_name:$t,cwd:$d,tool_input:$i}'; }
cmd() { wanted "$1" || return 0; check "$1" "$2" "$(bash_json "$3" "${4:-r}" "${5:-Bash}")" "${6:-}"; }
mcp() { wanted "$1" || return 0; check "$1" "$2" "$(mcp_json "$3" "$4" "${5:-r}")"; }

export FAKE_PRS="11 12"
section "-- at the limit: refused"
cmd "gh pr create" 2 'gh pr create --fill'
cmd "gh pr new" 2 'gh pr new --fill'
cmd "gh pr ready N" 2 'gh pr ready 7'
cmd "after cd &&" 2 'cd . && gh pr create --title x --body y'
cmd "PowerShell create" 2 'gh pr create --fill' r PowerShell
cmd "title value --draft is not the flag" 2 'gh pr create --title "--draft" --body y'
cmd "unquoted title value --draft is not the flag" 2 'gh pr create --title --draft --body y'
mcp "mcp create" 2 mcp__t3-code__pull_request_create '{"title":"x"}'
mcp "mcp create draft:false" 2 mcp__github__pull_request_create '{"draft":false}'
mcp "mcp update ready:true" 2 mcp__t3-code__pull_request_update '{"number":7,"ready":true}'
FAKE_PRS="11 12 13" cmd "over the limit" 2 'gh pr create --fill'

section "-- at the limit: allowed"
cmd "-d" 0 'gh pr create -d --fill'
cmd "--draft" 0 'gh pr create --fill --draft'
cmd "ready --undo" 0 'gh pr ready 7 --undo'
cmd "N already ready" 0 'gh pr ready 12'
cmd "double quoted words" 0 'git commit -m "then gh pr create --fill"'
cmd "single quoted words" 0 "grep -rn 'gh pr ready 7' ."
cmd "echo" 0 'echo gh pr create --fill'
cmd "heredoc body" 0 $'cat > notes.md <<\'END\'\ngh pr create --fill\ngh pr ready 7\nEND'
mcp "mcp create draft:true" 0 mcp__t3-code__pull_request_create '{"draft":true}'
mcp "mcp update without ready" 0 mcp__t3-code__pull_request_update '{"number":7,"title":"x"}'
mcp "mcp update ready:false" 0 mcp__t3-code__pull_request_update '{"number":7,"ready":false}'
cmd "no flow.json" 0 'gh pr create --fill' none
cmd "flow.json without ready_prs" 0 'gh pr create --fill' nolimit
cmd "-R picks the repo" 0 'gh pr create -R o/s --fill'
cmd "--repo= picks the repo" 0 'gh pr create --repo=o/s --fill'
cmd "-R picks a limited repo from an unlimited cwd" 2 'gh pr create -R o/r --fill' none
cmd "--repo= picks a limited repo from an unlimited cwd" 2 'gh pr create --repo=o/r --fill' none
cmd "unrelated command" 0 'ls -la && git status' r Bash no_gh_call
cmd "counting call" 2 'gh pr create --fill' r Bash one_list_call

section "-- at the limit: the other PR tools"
gh=mcp__github__
mcp "create_pull_request" 2 ${gh}create_pull_request '{"title":"x"}'
mcp "create_pull_request draft" 0 ${gh}create_pull_request '{"draft":true}'
mcp "mark ready" 2 ${gh}mark_pull_request_ready_for_review '{"pullNumber":7}'
mcp "update_pull_request draft:false" 2 ${gh}update_pull_request '{"pullNumber":7,"draft":false}'
mcp "pull_request_update draft:false" 2 mcp__t3-code__pull_request_update '{"number":7,"draft":false}'
mcp "update_pull_request title only" 0 ${gh}update_pull_request '{"pullNumber":7,"title":"x"}'
mcp "title text holding draft:false" 0 ${gh}update_pull_request '{"pullNumber":7,"title":"set \"draft\": false"}'
mcp "update_pull_request draft:true" 0 ${gh}update_pull_request '{"pullNumber":7,"draft":true}'
for k in number pr_number pull_number pullNumber; do
  mcp "already ready by $k" 0 ${gh}mark_pull_request_ready_for_review "{\"$k\":12}"
done
for i in '"repository":"o/r"' '"repository_full_name":"o/r"' '"repo_full_name":"o/r"' '"owner":"o","repo":"r"'; do
  mcp "repo from $i" 2 ${gh}create_pull_request "{$i}" none
done
matcher=$(jq -r '.hooks.PreToolUse[] | select(any(.hooks[].command; test("ready-limit"))) | .matcher' "$(dirname "$0")/../hooks.json" | tr -d '\r')
if jq -ne --arg m "${READY_LIMIT_MATCHER:-$matcher}" '["Bash","PowerShell","mcp__a__pull_request_create","mcp__a__pull_request_update","mcp__a__create_pull_request","mcp__a__update_pull_request","mcp__a__mark_pull_request_ready_for_review"]
    | all(test("^(" + $m + ")$")) and ("mcp__a__pull_request_read" | test("^(" + $m + ")$") | not)' >/dev/null; then
  echo "PASS: the matcher covers every PR tool"
else echo "FAIL: the matcher covers every PR tool ($matcher)"; echo "FAIL: matcher" > "$tmp/out/0000"; fi

section "-- under the limit: allowed"
export FAKE_PRS="11"
cmd "create" 0 'gh pr create --fill'
cmd "ready" 0 'gh pr ready 7'
cmd "PowerShell under" 0 'gh pr create --fill' r PowerShell
mcp "mcp create under" 0 mcp__t3-code__pull_request_create '{}'
mcp "mcp update under" 0 mcp__t3-code__pull_request_update '{"ready":true}'

section "-- unreadable limit or count: refused"
i=0
for bad in 'not json' '{"ready_prs": "two"}' '{"ready_prs": 2.5}' '{"ready_prs": true}'; do
  i=$((i + 1)); echo "$bad" > "$tmp/ctx/bad$i/flow.json"; cmd "flow.json $bad" 2 'gh pr create --fill' "bad$i"
done
FAKE_FAIL=1 cmd "gh count fails" 2 'gh pr create --fill'
check "malformed stdin" 0 'junk'
check "empty payload" 0 '{}'

section "-- the count drops drafts, bots and release PRs"
pr() { jq -nc --argjson n "$1" --argjson d "$2" --argjson b "$3" --arg h "$4" '{number:$n,isDraft:$d,author:{login:"x",is_bot:$b},headRefName:$h,baseRefName:"main",title:"t",state:"OPEN",labels:[]}'; }
{ pr 1 false false feat/a; pr 2 true false feat/b; pr 3 false true dependabot/x; pr 4 false false release-please--branches--main; } | jq -s . > "$tmp/prs.json"
export FAKE_JSON="$tmp/prs.json"
cmd "one countable PR of four is under 2" 0 'gh pr create --fill'
cmd "countable PR 1 is already ready" 0 'gh pr ready 1'
{ pr 1 false false feat/a; pr 5 false false feat/c; pr 2 true false feat/b; } | jq -s . > "$tmp/prs2.json"
export FAKE_JSON="$tmp/prs2.json"
cmd "two countable PRs reach 2" 2 'gh pr create --fill'

wait
cat "$tmp"/out/*[0-9]
fails=$(cat "$tmp"/out/*[0-9] | grep -c '^FAIL')
ran=0; for f in "$tmp"/out/1???; do [ -s "$f" ] && ran=$((ran + 1)); done
[ "$ran" = "$n" ] || { echo "FAIL: $n cases started, $ran reported"; fails=$((fails + 1)); }
[ "$fails" -eq 0 ] && echo && echo "all ready-limit hook tests passed"
exit "$fails"
