#!/bin/bash
# mage:rig/guard/dispatch
# Require explicit model selection and protect card ownership. See organizer/references/launch.md.
set -u
in=$(cat)
_dir="$(cd "$(dirname "$0")" && pwd)/lib"
[ -f "$_dir/report-guard.sh" ] && . "$_dir/report-guard.sh"
type report_guard >/dev/null 2>&1 || report_guard() { :; }

why=$(printf '%s' "$in" | python3 -I -W ignore "$_dir/dispatch.py" 2>&1); rc=$?
why=${why//$'\r'/}
if [ "$rc" != 0 ]; then
  why="The guard itself failed, so nothing was launched: $(tail -1 <<<"$why")
Check that python3 runs and that $_dir/dispatch.py is intact, or tell the operator."
fi
[ -n "$why" ] || exit 0
printf 'Blocked by rig/guard/dispatch:\n%s\nmage:rig/guard/dispatch\n' "$why" >&2
report_guard "rig/guard/dispatch" "T3 dispatch" "$(head -1 <<<"$why")"
exit 2
