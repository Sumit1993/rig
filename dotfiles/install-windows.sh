#!/bin/bash
# Windows side of the machine, run by install.sh: the claude-windows target of harnesses.json. Idempotent. RIG_WIN_HOME overrides the profile (tests).
# From Git Bash on native Windows the profile is $HOME, already holding the claude and codex targets (#199).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
. "$HERE/build-lib.sh"
common="$(cd "$HERE" && git rev-parse --git-common-dir 2>/dev/null || true)"
if [ -n "${RIG_SRC_ROOT:-}" ]; then DOT="$RIG_SRC_ROOT/dotfiles"
elif [ -n "$common" ]; then DOT="$(dirname "$(cd "$HERE" && cd "$common" && pwd)")/dotfiles"
else DOT="$HERE"; fi

NATIVE=
if [ -n "${RIG_WIN_HOME:-}" ]; then
  WIN_HOME="$RIG_WIN_HOME"
else
  case "$(uname -s)" in
    MINGW*|MSYS*) NATIVE=1; WIN_HOME="$HOME" ;;
    *) win_profile=$(grep -qi microsoft /proc/version 2>/dev/null && cmd.exe /c 'echo %USERPROFILE%' 2>/dev/null | tr -d '\r' || true)
       [ -n "$win_profile" ] || exit 0
       WIN_HOME=$(wslpath "$win_profile") ;;
  esac
fi
winpath() {
  if [ -n "$NATIVE" ]; then cygpath -w "$1"
  elif command -v wslpath >/dev/null 2>&1 && [ -z "${RIG_WIN_HOME:-}" ]; then wslpath -w "$1"
  else echo "$1"; fi
}

if [ -z "$NATIVE" ] && [ -d "$WIN_HOME/.claude" ]; then
  echo "→ Windows Claude Code plugin (harnesses.json target claude-windows, no hooks)"
  cb="$WIN_HOME/.rig/claude-plugin"
  bash "$HERE/build-claude-plugin.sh" "$cb" claude-windows >/dev/null
  ws="$WIN_HOME/.claude/settings.json"; [ -f "$ws" ] || echo '{}' > "$ws"
  cp "$ws" "$ws.bak-$(date +%s)"
  jq --arg p "$(winpath "$cb")" --slurpfile f "$HERE/settings.fragment.json" '
    .extraKnownMarketplaces = ((.extraKnownMarketplaces // {} | del(.rig)) + ($f[0].extraKnownMarketplaces | del(.rig))
                               + {"rig-local": {source: {source: "directory", path: $p}}})
    | .enabledPlugins = ((.enabledPlugins // {} | del(."rig@rig")) + ($f[0].enabledPlugins | del(."rig@rig")) + {"rig@rig-local": true})' \
    "$ws" > "$ws.tmp" && jq -e . "$ws.tmp" >/dev/null && mv "$ws.tmp" "$ws"
fi
