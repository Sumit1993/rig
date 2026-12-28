#!/bin/bash
# mage:rig/guard/dispatch
# PreToolUse hook on T3 launches, delegates and thread messages: the model fits the declared task, a board card is
# launched once and never while held, and the organizer gets each matter once. Rules: organizer, references/launch.md.
set -u
in=$(cat)
_dir="$(cd "$(dirname "$0")" && pwd)/lib"
[ -f "$_dir/report-guard.sh" ] && . "$_dir/report-guard.sh"
type report_guard >/dev/null 2>&1 || report_guard() { :; }

why=$(printf '%s' "$in" | python3 -I -W ignore "$_dir/dispatch.py" 2>&1); rc=$?
why=${why//$'\r'/}
if [ "$rc" != 0 ]; then
  # A broken guard must not launch unseen; a message still goes, or a lane could not report it.
  grep -qE '"tool_name" *: *"[^"]*__t3_thread_send"' <<<"$in" && exit 0
  why="The guard itself failed, so nothing was launched: $(tail -1 <<<"$why")
Check that python3 runs and that $_dir/dispatch.py and skills/organizer/references/models.md are intact, or tell the operator."
fi
[ -n "$why" ] || exit 0
printf 'Blocked by rig/guard/dispatch:\n%s\nmage:rig/guard/dispatch\n' "$why" >&2
report_guard "rig/guard/dispatch" "T3 dispatch" "$(head -1 <<<"$why")"
exit 2
