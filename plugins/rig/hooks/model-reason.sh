#!/bin/bash
# mage:rig/guard/model-reason
# PreToolUse hook: a T3 launch or delegate names its model, and Opus says why. Unnamed, the child
# inherits the caller's model. Quiet at level `best`. Story: organizer, references/models.md.
set -u
in=$(cat)

_dir="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}/hooks/lib"
[ -d "$_dir" ] || _dir="$(cd "$(dirname "$0")" && pwd)/lib"
for _l in json report-guard; do [ -f "$_dir/$_l.sh" ] && . "$_dir/$_l.sh"; done
type json_get >/dev/null 2>&1 || exit 0
type report_guard >/dev/null 2>&1 || report_guard() { :; }

tool=$(json_get "$in" "" .tool_name) || exit 0
case "$tool" in *t3_thread_launch | *delegate_task) ;; *) exit 0 ;; esac
cwd=$(json_get "$in" "" .cwd)
repo=$(git -C "${cwd:-.}" remote get-url origin 2>/dev/null | sed 's#\.git$##; s#.*[/:]##')
root=${AI_CONTEXT_ROOT:-$HOME/ai-context}
level=""
[ -n "$repo" ] && [ -f "$root/$repo/flow.json" ] && level=$(json_get "$(cat "$root/$repo/flow.json")" "" .models)
[ -n "$level" ] || level=$(tr -d '[:space:]' 2>/dev/null <"$root/models")
[ "$level" = best ] && exit 0

model=$(json_get "$in" "" .tool_input.modelSelection.model .tool_input.target.model)
brief=$(json_get "$in" "" .tool_input.message .tool_input.task)

if [ -z "$model" ]; then
  why="no model is named, so the thread would inherit yours."
elif grep -qi opus <<<"$model" && ! grep -qiE 'opus because:[[:space:]]*[^[:space:]]' <<<"$brief"; then
  why="Opus without a stated reason."
else
  exit 0
fi
cat >&2 <<MSG
Blocked by rig/guard/model-reason: $why
Pick by job (organizer, references/models.md). For Opus, add a line to the brief: "Opus because: <reason>".
mage:rig/guard/model-reason
MSG
report_guard "rig/guard/model-reason" "$tool" "$why"
exit 2
