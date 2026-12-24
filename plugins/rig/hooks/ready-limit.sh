#!/bin/bash
# mage:rig/guard/ready-limit
# PreToolUse hook: refuse one ready pull request too many. The limit is `ready_prs` in ~/ai-context/<repo>/flow.json;
# a project without that file has none. A limit or a count that can't be read refuses.
set -u
in=$(cat)

_dir="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}/hooks/lib"
[ -d "$_dir" ] || _dir="$(cd "$(dirname "$0")" && pwd)/lib"
for _l in json report-guard gh-command; do [ -f "$_dir/$_l.sh" ] && . "$_dir/$_l.sh"; done
type json_get >/dev/null 2>&1 || exit 0
type report_guard >/dev/null 2>&1 || report_guard() { :; }

tool=$(json_get "$in" "" .tool_name) || exit 0
repo="" number="" title="" verb="" branch="" makes_ready=0
case "$tool" in
  *pull_request_create|*create_pull_request) [ "$(json_get "$in" false .tool_input.draft)" = true ] || makes_ready=1 ;;
  *mark_pull_request_ready_for_review) makes_ready=1 ;;
  *pull_request_update|*update_pull_request)
    { [ "$(json_get "$in" false .tool_input.ready)" = true ] || grep -qE '"draft"[[:space:]]*:[[:space:]]*false' <<<"$in"; } && makes_ready=1 ;;
  *)
    cmd=$(json_get "$in" "" .tool_input.command) || exit 0
    grep -qE 'gh(\.exe)?[[:space:]].*(create|new|ready)' <<<"$cmd" || exit 0
    type gh_scan >/dev/null 2>&1 && command -v perl >/dev/null 2>&1 || exit 0
    while IFS= read -r -d $'\x1e' call; do
      IFS=$'\x1d' read -r -d '' -a words <<<"${call#*$'\x1f'}"
      draft=0 undo=0 r="" num="" title="" branch="" verb="${words[2]:-}"
      for ((i = 3; i < ${#words[@]}; i++)); do
        w=${words[i]%$'\n'}
        case "$w" in
          -R|--repo) r=${words[i+1]:-}; i=$((i + 1)) ;;
          --repo=*) r=${w#*=} ;;
          -t|--title) title=${words[i+1]:-}; i=$((i + 1)) ;;
          --title=*) title=${w#*=} ;;
          -b|--body|-F|--body-file|-B|--base|-H|--head|-l|--label|-a|--assignee|-r|--reviewer|-m|--milestone|-p|--project|-T|--template) i=$((i + 1)) ;;
          -d|--draft|--draft=true) draft=1 ;;
          --undo|--undo=true) undo=1 ;;
          https://*) num=${w##*/} ;;
          [!-]*) if [[ "$w" =~ ^[0-9]+$ ]]; then num=$w; else branch=$w; fi ;;
        esac
      done
      { [ "$verb" = ready ] && [ "$undo" = 0 ]; } || { [ "$verb" != ready ] && [ "$draft" = 0 ]; } || continue
      makes_ready=1 repo=${r%$'\n'} number=$num
      break
    done < <(printf '%s' "$cmd" | gh_scan calls 'gh(?:\.exe)?\s+pr\s+(?:create|new|ready)\b')
    ;;
esac
[ "$makes_ready" = 1 ] || exit 0
if [[ "$tool" == mcp__* ]]; then  # each server names the repo and the number its own way
  repo=$(json_get "$in" "" .tool_input.repository .tool_input.repository_full_name .tool_input.repo_full_name)
  o=$(json_get "$in" "" .tool_input.owner) r=$(json_get "$in" "" .tool_input.repo)
  [ -z "$repo" ] && [ -n "$o" ] && [ -n "$r" ] && repo=$o/$r
  number=$(json_get "$in" "" .tool_input.number .tool_input.pr_number .tool_input.pull_number .tool_input.pullNumber)
  title=$(json_get "$in" "" .tool_input.title)
fi

refuse() {
  cat >&2 <<MSG
Blocked by rig/guard/ready-limit: $1
$2
mage:rig/guard/ready-limit
MSG
  report_guard "rig/guard/ready-limit" "$tool" "$1"
  exit 2
}

if [ -z "$repo" ]; then
  cwd=$(json_get "$in" "" .cwd); type gh_posix_path >/dev/null 2>&1 && cwd=$(gh_posix_path "$cwd")
  repo=$(git -C "${cwd:-.}" remote get-url origin 2>/dev/null | sed -nE 's#.*github\.com[:/]##; s#\.git$##; p')
fi
repo=${repo#https://github.com/}
[ -n "$repo" ] || exit 0

flow="${AI_CONTEXT_ROOT:-$HOME/ai-context}/${repo##*/}/flow.json"
[ -e "$flow" ] || exit 0
limit=$(json_get "$(cat "$flow" 2>/dev/null)" none .ready_prs) || limit=unreadable
[ "$limit" = none ] && exit 0
[[ "$limit" =~ ^[0-9]+$ ]] || refuse "ready_prs in $flow is not a number ($limit)." "Ask the operator to fix the file; open the PR as a draft meanwhile."

# `limited_types`: the title types that need a place. Unset, every pull request does.
types=$(json_get "$(cat "$flow" 2>/dev/null)" none .limited_types | tr -d '[:space:]')
if [ "$types" = none ]; then types=""
elif [[ "$types" =~ ^\[(\"[A-Za-z]+\"(,\"[A-Za-z]+\")*)?\]$ ]]; then types=$(tr -d '"[]' <<<"$types" | tr 'A-Z,' 'a-z|'); [ -n "$types" ] || exit 0
else refuse "limited_types in $flow is not a list of words." "Ask the operator to fix the file; open the PR as a draft meanwhile."; fi
needs_place() {  # <title>; one without a type does, since nobody can tell what it is
  local type; type=$(sed -nE '1s/^[[:space:]]*([A-Za-z]+)(\([^)]*\))?!?:.*/\1/p' <<<"$1" | tr 'A-Z' 'a-z')
  [ -z "$types" ] || [ -z "$type" ] || [[ "|$types|" == *"|$type|"* ]]
}

prs=$(gh pr list -R "$repo" --state open --limit 200 --json number,isDraft,author,headRefName,title \
  --jq '.[] | select((.author.is_bot | not) and (.headRefName | startswith("release-please--") | not)) | "\(.number) \(.isDraft) \(.headRefName) \(.title)"' 2>/dev/null) \
  || refuse "could not count the ready pull requests of $repo." "Open it as a draft, or try again when GitHub answers."
if [ "$verb" = ready ] && [ -z "$number$branch" ]; then
  cwd=$(json_get "$in" "" .cwd); type gh_posix_path >/dev/null 2>&1 && cwd=$(gh_posix_path "$cwd")
  branch=$(git -C "${cwd:-.}" symbolic-ref --short HEAD 2>/dev/null)
fi
list=""
while read -r n is_draft head name; do
  [ -n "$n" ] || continue
  if [ "$n" = "$number" ] || { [ "$verb" = ready ] && [ -n "$branch" ] && [ "$head" = "$branch" ]; }; then
    [ "$is_draft" = false ] && exit 0
    title=${title:-$name}
  fi
  [ "$is_draft" = false ] && needs_place "$name" && list+="$n"$'\n'
done < <(tr -d '\r' <<<"$prs")
needs_place "$title" || exit 0
count=$(grep -c . <<<"$list")
[ "$count" -lt "$limit" ] && exit 0
refuse "$repo has $count ready pull requests and the limit is $limit: $(sed '/^$/d; s/^/#/' <<<"$list" | paste -sd' ' -)." \
  "Leave this one a draft: the branch is safe on GitHub and joins the next batch. For a blocker, first put a ready PR back to draft (gh pr ready <n> --undo).${types:+ Only $types need a place, read from the title: give --title when the work is something else, such as a fix.}"
