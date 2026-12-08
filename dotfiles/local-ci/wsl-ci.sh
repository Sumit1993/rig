#!/bin/bash
# wsl-ci.sh: build, clean and remove a dedicated WSL distro that runs Linux CI jobs locally under act.
# Run from Git Bash on Windows. Story: the `work` skill §3, local first.
set -euo pipefail

usage() {
  cat <<'EOF'
usage: wsl-ci.sh [--distro NAME] setup
       wsl-ci.sh [--distro NAME] clean <lane>
       wsl-ci.sh [--distro NAME] teardown --yes
NAME defaults to $RIG_CI_DISTRO, else rig-ci. Lane clones live in ~/$RIG_CI_LANES_DIR (default lanes).
EOF
}

WSL=${WSL:-wsl.exe}
distro=${RIG_CI_DISTRO:-rig-ci}
lanes_dir=${RIG_CI_LANES_DIR:-lanes}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

# wsl.exe prints UTF-16; strip NULs and CRs before matching names.
has_distro() { "$WSL" --list --quiet 2>/dev/null | tr -d '\0\r' | grep -qxF "$distro"; }
in_distro() { local user=$1; shift; "$WSL" -d "$distro" -u "$user" -- "$@"; }

setup() {
  if has_distro; then
    echo "distro $distro exists; reprovisioning in place"
  else
    "$WSL" --install Ubuntu-24.04 --name "$distro" --no-launch
  fi
  in_distro root bash -s -- "$lanes_dir" < "$here/provision.sh"
  "$WSL" --terminate "$distro"
  echo "Docker: enable Rancher Desktop > Preferences > WSL > Integrations > $distro, then check with:"
  echo "  $WSL -d $distro -- docker version"
  in_distro lane bash -lc 'node --version; pnpm --version; ~/bin/act --version; docker --version'
}

clean() {
  local lane=${1:-}
  if ! [[ $lane =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]]; then
    echo "clean: lane must be a plain name, got '$lane'" >&2
    exit 2
  fi
  has_distro || { echo "clean: no distro $distro" >&2; exit 1; }
  in_distro lane bash -c "rm -rf -- \"\$HOME/$lanes_dir/$lane\""
  in_distro lane bash -lc 'docker container prune -f' || echo "clean: docker unreachable; containers not pruned" >&2
}

teardown() {
  [ "${1:-}" = "--yes" ] || { echo "teardown: deletes $distro and everything in it; pass --yes" >&2; exit 2; }
  if has_distro; then "$WSL" --unregister "$distro"; else echo "no distro $distro"; fi
}

if [ "${1:-}" = "--distro" ]; then
  [ -n "${2:-}" ] || { usage >&2; exit 2; }
  distro=$2
  shift 2
fi

case "${1:-}" in
  setup) setup ;;
  clean) clean "${2:-}" ;;
  teardown) teardown "${2:-}" ;;
  -h|--help) usage ;;
  *) usage >&2; exit 2 ;;
esac
