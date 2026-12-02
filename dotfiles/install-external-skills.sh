#!/bin/bash
# Third-party skills, installed globally from dotfiles/external-skills.json at their pinned commits.
#   install-external-skills.sh          install or repair every skill in every dest root; idempotent
#   install-external-skills.sh --check  read-only: DRIFT for managed skills, WARN for any other broken skill
# A skill that fails rig_skill_guard is never installed; the previous install stays. Run by install.sh.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
. "$HERE/build-lib.sh"
MANIFEST="${RIG_EXTERNAL_MANIFEST:-$HERE/external-skills.json}"
SKILL_HOME="${RIG_SKILL_HOME:-$HOME}"
DATA="${RIG_DATA_DIR:-${XDG_DATA_HOME:-$HOME/.local/share}/rig}"
URL_BASE="${RIG_EXTERNAL_URL_BASE:-https://github.com/}"
STAMP=.rig-skill.json

root_of() { case $1 in claude) echo "$SKILL_HOME/.claude/skills" ;; agents) echo "$SKILL_HOME/.agents/skills" ;; *) return 1 ;; esac; }
skills() { jq -r '.skills | keys[]' "$MANIFEST"; }
field() { jq -r --arg s "$1" --arg p "$2" '.skills[$s] | getpath($p | split(".")) // empty' "$MANIFEST"; }
dests() { jq -r --arg s "$1" '.skills[$s].dests | keys[]' "$MANIFEST"; }
replaces() { jq -r --arg s "$1" '.skills[$s].replaces // [] | .[]' "$MANIFEST"; }

# A blobless clone per repo; git archive fetches only the blobs the pinned path needs.
fetch() { # <repo> <commit> -> prints the cache dir
  local repo=$1 commit=$2 cache="$DATA/external-cache/${1//\//__}"
  if [ ! -d "$cache/.git" ]; then
    rm -rf "$cache"; mkdir -p "$(dirname "$cache")"
    git clone -q --filter=blob:none --no-checkout "$URL_BASE$repo" "$cache" >&2
  fi
  git -C "$cache" cat-file -e "$commit^{commit}" 2>/dev/null || git -C "$cache" fetch -q --filter=blob:none origin "$commit" >&2
  echo "$cache"
}

# Export <path>@<commit> into <out> and write the stamp: repo, commit, path and each file's blob sha.
export_path() { # <cache> <repo> <commit> <path> <out>
  local cache=$1 repo=$2 commit=$3 path=$4 out=$5 tmp
  tmp=$(mktemp -d)
  git -C "$cache" archive --format=tar "$commit" "$path" | tar -x -C "$tmp"
  [ -d "$tmp/$path" ] || { rm -rf "$tmp"; echo "  ERROR: $repo@${commit:0:12} has no $path" >&2; return 1; }
  rm -rf "$out"; mkdir -p "$(dirname "$out")"; mv "$tmp/$path" "$out"; rm -rf "$tmp"
  git -C "$cache" ls-tree -r "$commit" -- "$path/" \
    | jq -Rn --arg r "$repo" --arg c "$commit" --arg p "$path" \
        '{repo: $r, commit: $c, path: $p, files: ([inputs | capture("^[0-9]+ blob (?<sha>[0-9a-f]+)\t(?<f>.*)$") | {key: (.f | ltrimstr($p + "/")), value: .sha}] | from_entries)}' \
    > "$out/$STAMP"
}

# Every upstream file at its stamped blob, the stamp at <commit>, and the guard passing; extra files allowed.
pristine() { # <dest> <commit>
  local f sha
  [ -f "$1/$STAMP" ] && [ "$(jq -r .commit "$1/$STAMP")" = "$2" ] && rig_skill_guard "$1" 2>/dev/null || return 1
  while IFS=$'\t' read -r f sha; do
    [ -f "$1/$f" ] && [ "$(git hash-object "$1/$f")" = "$sha" ] || return 1
  done < <(jq -r '.files | to_entries[] | "\(.key)\t\(.value)"' "$1/$STAMP")
}

backup() { # <dir>: move aside, never delete
  local dest="$DATA/external-backups/$(basename "$1")-$(date +%s)"
  mkdir -p "$DATA/external-backups"; mv "$1" "$dest"; echo "  moved $1 to $dest"
}

install_all() {
  local s d root repo commit path cache stage dest failed=0 old
  for s in $(skills); do
    repo=$(field "$s" repo); commit=$(field "$s" commit)
    cache=$(fetch "$repo" "$commit") || { echo "  ERROR: cannot fetch $repo@$commit" >&2; failed=1; continue; }
    for d in $(dests "$s"); do
      root=$(root_of "$d"); path=$(field "$s" "dests.$d"); dest="$root/$s"
      echo "→ $s ($repo@${commit:0:12}) into $root"
      if pristine "$dest" "$commit"; then
        echo "  current"
      else
        stage="$root/.rig-stage/$s"
        if ! export_path "$cache" "$repo" "$commit" "$path" "$stage" || ! rig_skill_guard "$stage"; then
          rm -rf "$root/.rig-stage"; echo "  ERROR: $s from $repo@${commit:0:12} fails the skill guard; the installed copy is unchanged" >&2
          failed=1; continue
        fi
        if [ -d "$dest" ] && [ ! -f "$dest/$STAMP" ]; then backup "$dest"; else rm -rf "$dest"; fi
        mv "$stage" "$dest"; rmdir "$root/.rig-stage"; echo "  installed"
      fi
      for old in $(replaces "$s"); do [ -e "$root/$old" ] && backup "$root/$old"; done
    done
  done
  return "$failed"
}

check_all() {
  set +e
  local drift=0 s d root dest commit f sha managed=" " dir out
  for s in $(skills); do
    commit=$(field "$s" commit)
    for d in $(dests "$s"); do
      root=$(root_of "$d"); dest="$root/$s"; managed="$managed$dest "
      if [ ! -f "$dest/$STAMP" ]; then echo "  DRIFT: $dest is not installed by rig"; drift=1; continue; fi
      [ "$(jq -r .commit "$dest/$STAMP")" = "$commit" ] || { echo "  DRIFT: $dest is at $(jq -r .commit "$dest/$STAMP" | cut -c1-12), manifest pins ${commit:0:12}"; drift=1; }
      while IFS=$'\t' read -r f sha; do
        if [ ! -f "$dest/$f" ]; then echo "  DRIFT: $dest/$f is missing"; drift=1
        elif [ "$(git hash-object "$dest/$f")" != "$sha" ]; then echo "  DRIFT: $dest/$f differs from upstream"; drift=1; fi
      done < <(jq -r '.files | to_entries[] | "\(.key)\t\(.value)"' "$dest/$STAMP")
      while IFS= read -r f; do
        echo "  NOTE: $dest/$f is not from upstream"
      done < <(cd "$dest" && find . -type f ! -name "$STAMP" | sed 's#^\./##' | sort \
               | comm -23 - <(jq -r '.files | keys[]' "$dest/$STAMP" | sort))
      out=$(rig_skill_guard "$dest" 2>&1) || { sed 's/^/  DRIFT: /' <<<"$out"; drift=1; }
      for f in $(replaces "$s"); do [ -e "$root/$f" ] && { echo "  DRIFT: $root/$f is replaced by $s; run install"; drift=1; }; done
    done
  done
  for d in claude agents; do
    for dir in "$(root_of "$d")"/*/; do
      dir=${dir%/}; [ -d "$dir" ] || continue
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
