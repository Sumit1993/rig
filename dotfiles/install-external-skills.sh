#!/bin/bash
# Third-party skills from dotfiles/external-skills.json, copied at their pinned commits into every skill root.
#   install-external-skills.sh          install or repair; idempotent
#   install-external-skills.sh --check  read-only: DRIFT for listed skills, WARN for any other broken skill
# A group is one skill: groups/<group>.md beside the manifest as SKILL.md, each member under references/<member>/
# with its SKILL.md renamed guide.md, so only the router is discovered.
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
skills() { jq -r '.skills // {} | keys[]' "$MANIFEST"; }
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
  git -C "$cache" cat-file -e "$2^{commit}" 2>/dev/null || git -C "$cache" fetch -q --filter=blob:none origin "$2" >&2 || return 1
  echo "$cache"
}

backup() { # move aside, never delete
  local folder
  mkdir -p "$DATA/external-backups" || return 1
  folder=$(mktemp -d "$DATA/external-backups/$(basename "$1").XXXXXX") || return 1
  mv "$1" "$folder/" || return 1
  echo "$folder/$(basename "$1")"
}

groups() { jq -r '.groups // {} | keys[]' "$MANIFEST"; }
members() { jq -cS --arg g "$1" '.groups[$g].members' "$MANIFEST"; }
router() { echo "$(dirname "$MANIFEST")/groups/$1.md"; }
digest() ( # names and contents of every file but the stamp; git hashes, as macOS may lack sha256sum
  cd "$1" || exit 1
  list=$(find . -type f ! -path "./$STAMP" | LC_ALL=C sort) || exit 1
  files=()
  while IFS= read -r file; do files+=("$file"); done <<<"$list"
  {
    echo "$list"
    git hash-object --no-filters -- "${files[@]}" || exit 1
    find . -type l ! -path "./$STAMP" | LC_ALL=C sort | while IFS= read -r link; do
      printf 'link\0%s\0' "$link"
      readlink "$link" || exit 1
    done
  } | git hash-object --stdin
)

group_drift() { # <group> <dir> -> one line per difference from the manifest, the router or the installed files
  local g=$1 dir=$2
  [ -f "$dir/$STAMP" ] || { echo "$dir is not installed by rig"; return; }
  [ "$(jq -cS .members "$dir/$STAMP" 2>/dev/null)" = "$(members "$g")" ] || echo "$dir has other members or pins than the list"
  cmp -s "$(router "$g")" "$dir/SKILL.md" || echo "$dir/SKILL.md differs from $(router "$g")"
  [ "$(jq -r .digest "$dir/$STAMP" 2>/dev/null)" = "$(digest "$dir")" ] || echo "$dir has changed, missing or extra files"
  rig_skill_guard "$dir" 2>&1 || true
}

build_group() { # <group> <work dir> -> <work dir>/<group>, validated; explicit returns, as callers' || turns off set -e
  local g=$1 work=$2 out="$2/$1" m repo commit path cache dir nested pins entries hash
  pins=$(members "$g") || return 1
  entries=$(jq -er 'to_entries[] | [.key, .value.repo, .value.commit, .value.path] | @tsv' <<<"$pins") || return 1
  mkdir -p "$out/references" || return 1
  cp "$(router "$g")" "$out/SKILL.md" || return 1
  while IFS=$'\t' read -r m repo commit path; do
    cache=$(fetch "$repo" "$commit") || { echo "  ERROR: cannot fetch $repo@$commit" >&2; return 1; }
    dir="$work/member/$m"; mkdir -p "$dir" || return 1
    case $path in # <commit>:<path> walks only that tree; a pathspec makes a blobless clone fetch every blob
      SKILL.md) git -C "$cache" show "$commit:SKILL.md" > "$dir/SKILL.md" || return 1 ;;
      *)
        [ "$path" = . ] && path=$commit || path="$commit:$path"
        git -C "$cache" -c core.autocrlf=false archive --format=tar "$path" | tar -x -C "$dir" || return 1 ;;
    esac
    rig_skill_guard "$dir" || return 1
    [ ! -e "$dir/guide.md" ] || { echo "  ERROR: $m already ships a guide.md" >&2; return 1; }
    mv "$dir/SKILL.md" "$dir/guide.md" && mv "$dir" "$out/references/$m" || return 1
  done <<<"$entries"
  nested=$(find "$out" -mindepth 2 -iname SKILL.md)
  [ -z "$nested" ] || { echo "  ERROR: nested SKILL.md: $nested" >&2; return 1; }
  rig_skill_guard "$out" || return 1
  hash=$(digest "$out") || return 1
  jq -n --argjson m "$pins" --arg d "$hash" '{members: $m, digest: $d}' > "$out/$STAMP"
}

swap_in() ( # <built dir> <root>. Only this run may clean its stage.
  local name stage dest lock old=""
  name=$(basename "$1"); dest="$2/$name"; lock="$2/.rig-lock-$name"
  mkdir -p "$2" && mkdir "$lock" || return 1
  trap 'rmdir "$lock"' EXIT
  stage=$(mktemp -d "$2/.rig-stage.XXXXXX") || return 1
  if ! cp -RP "$1" "$stage/new"; then rm -rf "$stage"; return 1; fi
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    if [ -f "$dest/$STAMP" ]; then
      old="$stage/old"
      mv "$dest" "$old" || { rm -rf "$stage"; return 1; }
    else
      old=$(backup "$dest") || { rm -rf "$stage"; return 1; }
      echo "  moved $dest to $old"
    fi
  fi
  if mv "$stage/new" "$dest"; then rm -rf "$stage"; return 0; fi
  if [ -n "$old" ] && ! mv "$old" "$dest"; then
    echo "  ERROR: recover $dest from $old" >&2; return 1
  fi
  rm -rf "$stage"; return 1
)

strays() { # <group> <root>: standalone copies rig installed of skills that now live in the group; a personal copy has no stamp
  local m
  for m in $(jq -r --arg g "$1" '.groups[$g].members | keys[]' "$MANIFEST"); do
    [ -f "$2/$m/$STAMP" ] && [ "$(jq -r --arg m "$m" '.skills // {} | has($m)' "$MANIFEST")" = false ] && echo "$2/$m"
  done
  return 0
}

retire() { # <group> <root>: only after the group is in place, so a skill is never in neither
  local stray old
  for stray in $(strays "$1" "$2"); do
    old=$(backup "$stray") || { echo "  ERROR: cannot move $stray aside" >&2; return 1; }
    echo "  moved $stray to $old, now part of $1"
  done
}

install_groups() {
  local g key root work failed=0
  for g in $(groups); do
    work=""
    for key in claude agents; do
      root=$(root_of "$key"); echo "→ $g (group) into $root"
      if [ -z "$(group_drift "$g" "$root/$g")" ]; then echo "  current"; retire "$g" "$root" || failed=1; continue; fi
      if [ -z "$work" ]; then
        work=$(mktemp -d) || return 1
        build_group "$g" "$work" || { echo "  ERROR: group $g failed to build; the installed copies are unchanged" >&2; failed=1; break; }
      fi
      if swap_in "$work/$g" "$root"; then echo "  installed"; retire "$g" "$root" || failed=1; else echo "  ERROR: cannot install $g into $root" >&2; failed=1; fi
    done
    [ -z "$work" ] || rm -rf "$work"
  done
  return "$failed"
}

install_all() {
  local s key path root dest repo commit cache stage tmp tree old failed=0
  for s in $(skills); do
    repo=$(field "$s" repo); commit=$(field "$s" commit)
    cache=$(fetch "$repo" "$commit") || { echo "  ERROR: cannot fetch $repo@$commit" >&2; failed=1; continue; }
    while IFS=$'\t' read -r key path; do
      root=$(root_of "$key"); dest="$root/$s"
      echo "→ $s ($repo@${commit:0:12}) into $root"
      if [ "$(stamped "$dest")" = "$commit" ] && rig_skill_guard "$dest" 2>/dev/null; then
        echo "  current"
      else
        tmp=$(mktemp -d); stage="$tmp/$s"; mkdir "$stage"
        if [ "$path" = . ]; then tree=$commit; else tree="$commit:$path"; fi
        if ! git -C "$cache" archive --format=tar "$tree" | tar -x -C "$stage" || ! rig_skill_guard "$stage"; then
          rm -rf "$tmp"; echo "  ERROR: $s at ${commit:0:12} fails the skill guard; the installed copy is unchanged" >&2
          failed=1; continue
        fi
        jq -n --arg r "$repo" --arg c "$commit" --arg p "$path" '{repo: $r, commit: $c, path: $p}' > "$stage/$STAMP"
        if ! swap_in "$stage" "$root"; then
          rm -rf "$tmp"; echo "  ERROR: cannot install $s into $root" >&2
          failed=1; continue
        fi
        rm -rf "$tmp"; echo "  installed"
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
  for s in $(groups); do
    for key in claude agents; do
      dest="$(root_of "$key")/$s"; managed="$managed$dest "
      out=$(group_drift "$s" "$dest")
      [ -z "$out" ] || { sed 's/^/  DRIFT: /' <<<"$out"; drift=1; }
      for old in $(strays "$s" "$(root_of "$key")"); do echo "  DRIFT: $old now belongs to the group $s; run install"; drift=1; managed="$managed$old "; done
    done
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
rc=0
install_groups || rc=1
install_all
exit $rc
