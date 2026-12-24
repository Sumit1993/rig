#!/bin/bash
# rig bootstrap for a new machine. Idempotent. Requires: jq, git, gh (authed).
#   install.sh           install every harness found, as dotfiles/harnesses.json declares
#   install.sh --check   read-only: report drift per harness, exit 1 on any
# RIG_SRC_ROOT overrides the checkout the doctrine is read from (tests); RIG_WIN_HOME the Windows profile.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
. "$HERE/build-lib.sh"
# Windows jq.exe writes CRLF, and every hook's $(jq -r ...) would keep the \r: README §Native Windows.
if [ "$(printf '"a"' | jq -r . 2>/dev/null)" = $'a\r' ]; then
  echo "  ERROR: jq writes CRLF; put an LF jq shim ahead of jq.exe on PATH (README §Native Windows)." >&2
  exit 1
fi
CLAUDE="$HOME/.claude"
CODEX_DIR="${CODEX_HOME:-$HOME/.codex}"
DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/rig"

# Doctrine comes from the MAIN checkout, never a linked worktree: a worktree is removed on merge, and
# every session afterwards would launch with its import unresolved.
common="$(cd "$HERE" && git rev-parse --git-common-dir 2>/dev/null || true)"
if [ -n "${RIG_SRC_ROOT:-}" ]; then
  src_root="$RIG_SRC_ROOT"
elif [ -n "$common" ]; then
  src_root="$(dirname "$(cd "$HERE" && cd "$common" && pwd)")"
else
  src_root="$(cd "$HERE/.." && pwd)"
fi
DOT="$src_root/dotfiles"

# CLAUDE.md is an import stub, not a copy: Claude Code reads no user-level AGENTS.md, but CLAUDE.md can
# @-import it, so the body stays under version control with no second copy to drift. Never import a
# plugin-cache path; those carry a version string that changes on update.
MARKER="Edit the imported files in the rig repo, not here. Anything below this line is machine-local."
# Native Windows Claude Code cannot resolve a Git Bash path like /e/sources; cygpath -m gives E:/sources.
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*) command -v cygpath >/dev/null 2>&1 \
    || { echo "  ERROR: no cygpath; CLAUDE.md imports would not resolve. Run from Git Bash (README §Native Windows)." >&2; exit 1; }
    native_path() { cygpath -m "$1"; } ;;
  *) native_path() { echo "$1"; } ;;
esac
claude_header() {
  printf '@%s\n' "$(native_path "$DOT/AGENTS.md")"
  for o in $(rig_overlays claude); do printf '@%s\n' "$(native_path "$DOT/$o")"; done
  printf '\n%s\n' "$MARKER"
}
# The operator's lines after the machine-local marker survive every rewrite.
claude_md_wanted() {
  claude_header
  [ -f "$CLAUDE/CLAUDE.md" ] && awk 'found {print} /Anything below this line is machine-local\./ {found=1}' "$CLAUDE/CLAUDE.md"
  return 0
}

win_home() {
  if [ -n "${RIG_WIN_HOME:-}" ]; then echo "$RIG_WIN_HOME"; return; fi
  local p
  p=$(grep -qi microsoft /proc/version 2>/dev/null && cmd.exe /c 'echo %USERPROFILE%' 2>/dev/null | tr -d '\r' || true)
  [ -n "$p" ] && wslpath "$p"
}
# Highest version, not newest mtime: a client may touch an old cache dir after installing the new one.
newest_dir() { ls -d "$@" 2>/dev/null | sort -V | tail -1; }

# ---------------------------------------------------------------------------------------------- --check
check() {
  set +e +o pipefail  # a report: every probe runs, an empty one is not an error
  local drift=0 t dir kind declared installed rev cc_rev="" wh
  flag() { echo "  DRIFT: $*"; drift=1; }
  names() { # <dir> <kind>
    case $2 in
      skills) for d in "$1"/skills/*/SKILL.md; do [ -f "$d" ] && basename "$(dirname "$d")"; done ;;
      hooks) for f in "$1"/hooks/*.sh; do [ -f "$f" ] && basename "$f"; done ;;
      agents) for f in "$1"/agents/*.md; do [ -f "$f" ] && basename "$f" .md; done ;;
    esac | sort
  }
  compare() { # <target> <installed-dir>
    for kind in skills hooks agents; do
      declared=$(rig_list "$1" "$kind" | sort); installed=$(names "$2" "$kind")
      comm -23 <(echo "$declared") <(echo "$installed") | grep . | sed "s/^/declared, not installed: $kind\//" | while read -r l; do echo "  DRIFT: $l"; done
      comm -13 <(echo "$declared") <(echo "$installed") | grep . | sed "s/^/installed, not declared: $kind\//" | while read -r l; do echo "  DRIFT: $l"; done
      [ "$(comm -3 <(echo "$declared") <(echo "$installed") | grep -c .)" = 0 ] || drift=1
    done
  }
  revision() { # <label> <commit> <version>
    echo "  revision: ${2:0:12} ($3)"
    [ -z "$cc_rev" ] || [ "${2%+dirty}" = "$cc_rev" ] || flag "$1 is built from ${2:0:12}, the CC plugin cache from ${cc_rev:0:12}; rebuild both from one release"
  }
  stamp() { # <label> <.rig-build.json>
    if [ -f "$2" ]; then revision "$1" "$(jq -r .commit "$2")" "$(jq -r .version "$2")"
    else flag "$1 has no build stamp ($2); rebuild with install.sh"; fi
  }
  doctrine_check() { # <target> <dest>
    if [ -L "$2" ]; then flag "$2 is a symlink; install.sh generates it now"
    elif [ ! -f "$2" ]; then flag "$2 missing"
    elif ! cmp -s <(rig_doctrine "$1" "$DOT") "$2"; then flag "$2 differs from AGENTS.md + $(rig_overlay_names "$1"); re-run install.sh"
    else echo "  doctrine: $2 current"; fi
  }

  rig_check_manifest || flag "harnesses.json fails its own checks"

  echo "claude (Claude Code)"
  dir=$(jq -r '.plugins["rig@rig"][0].installPath // empty' "$CLAUDE/plugins/installed_plugins.json" 2>/dev/null || true)
  if [ -n "$dir" ] && [ -d "$dir" ]; then
    cc_rev=$(jq -r '.plugins["rig@rig"][0].gitCommitSha // empty' "$CLAUDE/plugins/installed_plugins.json")
    echo "  installed: $dir"
    echo "  revision: ${cc_rev:0:12} ($(jq -r '.plugins["rig@rig"][0].version // "?"' "$CLAUDE/plugins/installed_plugins.json"))"
    compare claude "$dir"
  else
    flag "rig@rig is not in $CLAUDE/plugins/installed_plugins.json"
  fi
  if [ -f "$CLAUDE/CLAUDE.md" ] && cmp -s <(claude_md_wanted) "$CLAUDE/CLAUDE.md"; then echo "  doctrine: CLAUDE.md imports current"
  else flag "$CLAUDE/CLAUDE.md does not import AGENTS.md and $(rig_overlay_names claude) from $DOT"; fi

  if command -v codex >/dev/null 2>&1; then
    echo "codex (WSL Codex CLI)"
    dir=$(newest_dir "$CODEX_DIR"/plugins/cache/rig-local/rig/*/)
    if [ -n "$dir" ]; then
      echo "  installed: $dir"; compare codex "$dir"
      stamp codex "$DATA_DIR/codex-plugin/.rig-build.json"
      codex_trust "$dir"
    else
      flag "no rig plugin under $CODEX_DIR/plugins/cache/rig-local"
    fi
    doctrine_check codex "$CODEX_DIR/AGENTS.md"
  else
    echo "codex: not installed, skipped"
  fi

  wh=$(win_home || true)
  if [ -n "$wh" ]; then
    if [ -d "$wh/.claude" ]; then
      echo "claude-windows (Windows Claude Code)"
      dir=$(newest_dir "$wh"/.claude/plugins/cache/rig-local/rig/*/); [ -n "$dir" ] || dir="$wh/.rig/claude-plugin/plugins/rig"
      echo "  installed: $dir"; compare claude-windows "$dir"
      stamp claude-windows "$wh/.rig/claude-plugin/plugins/rig/.rig-build.json"
    fi
  fi

  if command -v agy >/dev/null 2>&1; then
    echo "agy (Antigravity CLI)"
    dir="$HOME/.gemini/config/plugins/rig"
    if [ -d "$dir" ]; then
      echo "  installed: $dir"; compare agy "$dir"
      stamp agy "$DATA_DIR/agy-plugin/.rig-build.json"
    else
      flag "no rig plugin at $dir"
    fi
    cmp -s "$HOME/.gemini/GEMINI.md" "$DOT/GEMINI.md" && echo "  doctrine: GEMINI.md current" || flag "$HOME/.gemini/GEMINI.md differs from $DOT/GEMINI.md; re-run install.sh"
    doctrine_check agy "$HOME/.gemini/AGENTS.md"
  else
    echo "agy: not installed, skipped"
  fi

  echo "external skills (external-skills.json)"
  bash "$HERE/install-external-skills.sh" --check || drift=1

  [ "$drift" -eq 0 ] && echo "no drift" || echo "drift found"
  return "$drift"
}

# Codex itself says which hooks it runs (`hooks/list` of its app server): one changed since its approval is
# skipped, and its hash format is Codex's own. No answer is drift, never "trusted".
codex_trust() { # <installed-dir>
  local list name state
  [ -f "$1/hooks/hooks.json" ] || return 0
  # A subshell, so a Codex that dies at once cannot take the installer with it.
  list=$(
    trap '' PIPE
    coproc CODEX_APP { CODEX_HOME="$CODEX_DIR" exec timeout 20 codex app-server 2>/dev/null; }
    pid=$CODEX_APP_PID; exec {in}>&"${CODEX_APP[1]}" {out}<&"${CODEX_APP[0]}"
    printf '%s\n' '{"id":1,"method":"initialize","params":{"clientInfo":{"name":"rig","version":"1"}}}' \
      '{"method":"initialized"}' '{"id":2,"method":"hooks/list","params":{"cwds":["."]}}' >&"$in"
    while IFS= read -r m <&"$out"; do
      [ "$(jq -r '.id // empty' <<<"$m" | tr -d '\r')" != 2 ] || { echo "$m"; break; }
    done
    kill "$pid"
  ) 2>/dev/null || true
  list=$(jq -r '[.result.data[]?.hooks[]? | select(.pluginId == "rig@rig-local")] | unique_by(.key)[]
    | [((.command // .key) | split("/")[-1] | gsub("\"";"")), (if .enabled then .trustStatus else "switched off" end)] | @tsv' <<<"$list" 2>/dev/null | tr -d '\r') || list=""
  [ -n "$list" ] || { echo "  DRIFT: Codex did not say which rig hooks it runs (open /hooks in Codex)"; drift=1; return 0; }
  while IFS=$'\t' read -r name state; do
    if [ "$state" = trusted ]; then echo "  hook $name: trusted"
    else echo "  DRIFT: hook $name: $state (open /hooks in Codex)"; drift=1; fi
  done <<<"$list"
}

# json_edit <file> [jq args...] <filter>: rewrite a settings file in place, with a backup. A file jq cannot
# parse (comments, trailing commas) is left alone with a warning rather than aborting the install.
json_edit() {
  local f=$1; shift
  if ! jq -e . "$f" >/dev/null 2>&1; then
    echo "  WARN: $f is not plain JSON (comments?); left unchanged. Remove the comments and re-run, or edit it by hand." >&2
    return 1
  fi
  cp "$f" "$f.bak-$(date +%s)"
  jq "$@" "$f" > "$f.tmp" && jq -e . "$f.tmp" >/dev/null && mv "$f.tmp" "$f"
}

if [ "${1:-}" = "--check" ]; then
  check; exit $?
fi

# ---------------------------------------------------------------------------------------------- install
for f in AGENTS.md $(for t in $(rig_targets); do rig_overlays "$t"; done | sort -u); do
  if [ ! -f "$DOT/$f" ]; then
    echo "  ERROR: no $f at $DOT, the main checkout is behind this branch." >&2
    echo "  Merge first, then re-run; an import of a missing file breaks every session." >&2
    exit 1
  fi
done
mkdir -p "$CLAUDE"

echo "→ CLAUDE.md (imports AGENTS.md + $(rig_overlay_names claude))"
if [ -f "$CLAUDE/CLAUDE.md" ] && cmp -s <(claude_md_wanted) "$CLAUDE/CLAUDE.md"; then
  echo "  imports current, machine-local lines untouched"
else
  if [ -f "$CLAUDE/CLAUDE.md" ]; then
    bak="$CLAUDE/CLAUDE.md.bak-$(date +%s)"; cp "$CLAUDE/CLAUDE.md" "$bak"
    if grep -q 'Anything below this line is machine-local\.' "$CLAUDE/CLAUDE.md"; then
      echo "  imports rewritten, machine-local lines kept; backup: $bak"
    else
      # No marker: the whole body is replaced, and anything machine-local in it is not carried over.
      echo "  WARNING: existing CLAUDE.md has no machine-local marker; it is replaced." >&2
      echo "  backup:  $bak — re-add anything you still want BELOW the marker line." >&2
    fi
  fi
  wanted=$(claude_md_wanted); printf '%s\n' "$wanted" > "$CLAUDE/CLAUDE.md"
fi

AGY="$HOME/.gemini/antigravity-cli"
if [ -d "$AGY" ]; then
  # rig ships no status line; a script goes only once its settings entry is gone.
  { [ ! -f "$AGY/settings.json" ] || json_edit "$AGY/settings.json" 'if (.statusLine.command // "") | test("statusline[.]sh") then del(.statusLine) else . end'; } && rm -f "$AGY/statusline.sh"
  # A copy, not a symlink: Git Bash's ln copies on Windows, and --check compares contents either way.
  echo "→ agy GEMINI.md"
  rm -f "$HOME/.gemini/GEMINI.md"; cp "$DOT/$(rig_field agy doctrine.file)" "$HOME/.gemini/GEMINI.md"
  echo "→ agy AGENTS.md"
  rig_write_doctrine "$HOME/.gemini/AGENTS.md" agy "$DOT"
  if command -v agy >/dev/null 2>&1; then
    echo "→ agy plugin (harnesses.json target agy)"
    b="$DATA_DIR/agy-plugin"
    bash "$HERE/build-agy-plugin.sh" "$b" >/dev/null && agy plugin install "$b"
  fi
fi

if command -v codex >/dev/null 2>&1; then
  echo "→ codex plugin (harnesses.json target codex)"
  mkdir -p "$CODEX_DIR"  # marketplace add fails on a machine with no CODEX_HOME yet (#141)
  cb="$DATA_DIR/codex-plugin"
  bash "$HERE/build-codex-plugin.sh" "$cb" codex >/dev/null
  codex plugin marketplace add "$cb" >/dev/null 2>&1 || echo "  WARN: codex plugin marketplace add $cb failed" >&2
  codex plugin add rig@rig-local >/dev/null 2>&1 || echo "  WARN: codex plugin add rig@rig-local failed" >&2
  echo "  open /hooks in Codex to review and trust the rig hooks; a rebuild that changes a hook asks again."
  echo "→ codex AGENTS.md (generated: AGENTS.md has no @-import in Codex)"
  rig_write_doctrine "$CODEX_DIR/AGENTS.md" codex "$DOT"
fi

bash "$HERE/install-windows.sh"

echo "→ external skills (external-skills.json, pinned; a skill failing the guard is not installed)"
bash "$HERE/install-external-skills.sh" || echo "  WARN: an external skill failed to install; see above" >&2

echo "→ settings.json (deep-merge: fragment overlays existing; permissions.allow unions; old rig status line dropped)"
if [ -f "$CLAUDE/settings.json" ]; then
  json_edit "$CLAUDE/settings.json" --slurpfile frag "$HERE/settings.fragment.json" '. as $cur | $frag[0] as $f | ($cur * $f)
    | .permissions.allow = (($cur.permissions.allow // []) + ($f.permissions.allow // []) | unique)
    | if (.statusLine.command // "") | test("statusline-command[.]sh") then del(.statusLine) else . end' \
    && rm -f "$CLAUDE/statusline-command.sh"
else
  cp "$HERE/settings.fragment.json" "$CLAUDE/settings.json"
fi

echo "→ done. Restart Claude Code; the rig marketplace + rig plugin load from settings."
echo "   Skills arrive under the rig: prefix, one per directory in plugins/rig/skills/."
echo "   If migrating FROM a machine with loose copies in ~/.claude/skills/, run dedupe.sh next."
echo "   install.sh --check reports drift between harnesses.json and what each harness has."
