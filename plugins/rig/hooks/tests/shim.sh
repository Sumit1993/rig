#!/bin/bash
# Sourced by the hook suites that build a private PATH. Each entry execs the real binary by absolute path:
# a copied or linked MSYS binary loads a second runtime DLL, which Git for Windows 2.56.1(2) refuses (rc 127).
shim() { # <binary> <dir>: writes <dir>/<name without .exe>; returns non-zero when it can't
  local n=${1##*/} q
  n=${n%.exe}
  [ -e "$2/$n" ] && return 0
  q=${1//\'/\'\\\'\'}
  printf "#!/bin/sh\nexec '%s' \"\$@\"\n" "$q" > "$2/$n" && chmod +x "$2/$n"
}
shim_dir() { # <dir> <binary>...: shims each executable file; exits the suite when one fails
  local d=$1 f; shift
  for f in "$@"; do
    [ -f "$f" ] && [ -x "$f" ] || continue
    shim "$f" "$d" || { echo "FAIL: cannot shim $f into $d"; exit 1; }
  done
}
require_shims() { # <dir> <name>...: exits the suite when a required entry is missing
  local d=$1 n; shift
  for n in "$@"; do [ -x "$d/$n" ] || { echo "FAIL: $d has no $n"; exit 1; }; done
}
