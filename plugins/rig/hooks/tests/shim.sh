#!/bin/bash
# Sourced by the hook suites that build a private PATH. Each entry execs the real binary by absolute path:
# a copied or linked MSYS binary loads a second runtime DLL, which Git for Windows 2.56.1(2) refuses (rc 127).
shim() { # <binary> <dir>: writes <dir>/<name without .exe>
  local n=${1##*/}; n=${n%.exe}
  [ -e "$2/$n" ] && return 0
  printf '#!/bin/sh\nexec "%s" "$@"\n' "$1" > "$2/$n" && chmod +x "$2/$n"
}
