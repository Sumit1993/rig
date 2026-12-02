#!/bin/bash
# Third-party skills from dotfiles/external-skills.json, copied at their pinned commits into every skill root.
#   install-external-skills.sh          install or repair; idempotent
#   install-external-skills.sh --check  read-only: DRIFT for listed skills, WARN for any other broken skill
# A copy that fails rig_skill_guard is never installed; the previous one stays. Run by install.sh.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
. "$HERE/build-lib.sh"
MANIFEST="${RIG_EXTERNAL_MANIFEST:-$HERE/external-skills.json}"
SKILL_HOME="${RIG_SKILL_HOME:-$HOME}"
DATA="${RIG_DATA_DIR:-${XDG_DATA_HOME:-$HOME/.local/share}/rig}"
URL_BASE="${RIG_EXTERNAL_URL_BASE:-https://github.com/}"
STAMP=.rig-skill.json

root_of() { case $1 in claude) echo "$SKILL_HOME/.claude/skills" ;; agents) echo "$SKILL_HOME/.agents/skills" ;; esac; }
skills() { jq -r '.skills | keys[]' "$MANIFEST"; }
field() { jq -r --arg s "$1" --arg f "$2" '.skills[$s][$f] // empty' "$MANIFEST"; }
# <skill> -> "<root-key>\t<path in repo>" per root; path is shorthand for the same folder in both.
dests() { jq -r --arg s "$1" '.skills[$s] | (.dests // {claude: .path, agents: .path}) | to_entries[] | "\(.key)\t\(.value)"' "$MANIFEST"; }
replaces() { jq -r --arg s "$1" '.skills[$s].replaces // [] | .[]' "$MANIFEST"; }
stamped() { [ -f "$1/$STAMP" ] && jq -r .commit "$1/$STAMP"; }

fetch() { # <repo> <commit> -> cache dir; a blobless clone, so archive fetches only the blobs it needs
  local cache="$DATA/external-cache/${1//\//__}"
  if [ ! -d "$cache/.git" ]; then
    rm -rf "$cache"; mkdir -p "$(dirname "$cache")"
    git clone -q --filter=blob:none --no-checkout "$URL_BASE$1" "$cache" >&2
  fi
  git -C "$cache" cat-file -e "$2^{commit}" 2>/dev/null || git -C "$cache" fetch -q --filter=blob:none origin "$2" >&2
  echo "$cache"
}

backup() { # move aside, never delete
  local dest="$DATA/external-backups/$(basename "$1")-$(date +%s)"
  mkdir -p "$DATA/external-backups"; mv "$1" "$dest"; echo "  moved $1 to $dest"
}

install_all() {
  local s key path root dest repo commit cache stage tmp old failed=0
  for s in $(skills); do
    repo=$(field "$s" repo); commit=$(field "$s" commit)
    cache=$(fetch "$repo" "$commit") || { echo "  ERROR: cannot fetch $repo@$commit" >&2; failed=1; continue; }
    while IFS=$'\t' read -r key path; do
      root=$(root_of "$key"); dest="$root/$s"; stage="$root/.rig-stage/$s"
      echo "→ $s ($repo@${commit:0:12}) into $root"
      if [ "$(stamped "$dest")" = "$commit" ] && rig_skill_guard "$dest" 2>/dev/null; then
        echo "  current"
      else
        tmp=$(mktemp -d); rm -rf "$root/.rig-stage"; mkdir -p "$root/.rig-stage"
        git -C "$cache" archive --format=tar "$commit" "$path" | tar -x -C "$tmp"
        if [ "$path" = . ]; then mv "$tmp" "$stage"; else [ -d "$tmp/$path" ] && mv "$tmp/$path" "$stage"; rm -rf "$tmp"; fi
        if [ ! -d "$stage" ] || ! rig_skill_guard "$stage"; then
          rm -rf "$root/.rig-stage"; echo "  ERROR: $s at ${commit:0:12} fails the skill guard; the installed copy is unchanged" >&2
          failed=1; continue
        fi
        jq -n --arg r "$repo" --arg c "$commit" --arg p "$path" '{repo: $r, commit: $c, path: $p}' > "$stage/$STAMP"
        if [ -d "$dest" ] && [ ! -f "$dest/$STAMP" ]; then backup "$dest"; else rm -rf "$dest"; fi
        mv "$stage" "$dest"; rm -rf "$root/.rig-stage"; echo "  installed"
      fi
      for old in $(replaces "$s"); do [ -e "$root/$old" ] && backup "$root/$old"; done
    done < <(dests "$s")
  done
  return "$failed"
}

check_all() {
  set +e
  local drift=0 s key path root dest commit have out dir managed=" " old
  for s in $(skills); do
    commit=$(field "$s" commit)
    while IFS=$'\t' read -r key path; do
      root=$(root_of "$key"); dest="$root/$s"; managed="$managed$dest "
      have=$(stamped "$dest")
      if [ -z "$have" ]; then echo "  DRIFT: $dest is not installed by rig"; drift=1; continue; fi
      [ "$have" = "$commit" ] || { echo "  DRIFT: $dest is at ${have:0:12}, the list pins ${commit:0:12}"; drift=1; }
      out=$(rig_skill_guard "$dest" 2>&1) || { sed 's/^/  DRIFT: /' <<<"$out"; drift=1; }
      for old in $(replaces "$s"); do [ -e "$root/$old" ] && { echo "  DRIFT: $root/$old is replaced by $s; run install"; drift=1; }; done
    done < <(dests "$s")
  done
  for key in claude agents; do
    for dir in "$(root_of "$key")"/*/; do
      dir=${dir%/}
      case "$managed" in *" $dir "*) continue ;; esac
      [ -f "$dir/SKILL.md" ] || continue
      rig_skill_guard "$dir" 2>&1 | sed 's/^/  WARN: /'
    done
  done
  [ "$drift" -eq 0 ] && echo "  external skills: no drift"
  return "$drift"
}

if [ "${1:-}" = "--check" ]; then check_all; exit $?; fi
install_all
