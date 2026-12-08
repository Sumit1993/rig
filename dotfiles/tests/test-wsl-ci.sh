#!/bin/bash
# wsl-ci.sh as a black box against a stub WSL CLI; no real wsl.exe, no network.
# Evidence: real wsl.exe lists distros as UTF-16 with NULs and CRLF, so a naive grep misses or prefix-matches names.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
S="$ROOT/dotfiles/local-ci/wsl-ci.sh"
fails=0; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
check() { if eval "$2"; then echo "PASS: $1"; else echo "FAIL: $1"; fails=$((fails+1)); fi; }

# The stub logs one line per call to $STUB_LOG, lists distros from $STUB_LIST (raw bytes),
# fails any call containing $STUB_FAIL_ON, and saves stdin of `bash -s` calls to $STUB_LOG.stdin.
cat > "$T/stub.sh" <<'STUB'
#!/bin/bash
printf '%s\n' "$*" | tr '\n' ' ' >> "$STUB_LOG"; echo >> "$STUB_LOG"
if [ "${1:-}" = "--list" ]; then cat "$STUB_LIST" 2>/dev/null; exit 0; fi
case " $* " in *" bash -s "*) cat > "$STUB_LOG.stdin";; esac
if [ -n "${STUB_FAIL_ON:-}" ]; then case "$*" in *"$STUB_FAIL_ON"*) exit 1;; esac; fi
exit 0
STUB
chmod +x "$T/stub.sh"

export WSL="$T/stub.sh" STUB_LOG="$T/log" STUB_LIST="$T/list"
unset RIG_CI_DISTRO RIG_CI_LANES_DIR STUB_FAIL_ON
run() { : > "$STUB_LOG"; rm -f "$STUB_LOG.stdin"; OUT=$(bash "$S" "$@" 2>"$T/err" </dev/null); RC=$?; ERR=$(cat "$T/err"); LOG=$(cat "$STUB_LOG"); }
list_plain() { printf '%s\n' "$@" > "$STUB_LIST"; }
list_utf16() { printf '%s\r\n' "$@" | iconv -f UTF-8 -t UTF-16LE > "$STUB_LIST" 2>/dev/null \
  || printf '%s\r\n' "$@" | sed 's/./&\x00/g' > "$STUB_LIST"; }

# --- usage and argument errors
run -h; check "-h prints usage, exit 0" '[ $RC -eq 0 ] && grep -qi usage <<<"$OUT$ERR"'
run --help; check "--help exits 0" '[ $RC -eq 0 ]'
run; check "no command: usage on stderr, exit 2" '[ $RC -eq 2 ] && grep -qi usage <<<"$ERR"'
run bogus; check "unknown command: usage on stderr, exit 2" '[ $RC -eq 2 ] && grep -qi usage <<<"$ERR"'
run --distro; check "--distro without a value exits 2" '[ $RC -eq 2 ]'

# --- setup
list_plain other; run setup
check "setup, distro absent: installs Ubuntu-24.04 by name, no launch" 'grep -q -- "--install Ubuntu-24.04 --name rig-ci --no-launch" <<<"$LOG"'
check "setup: provisions as root via bash -s with the lanes dir" 'grep -q -- "-d rig-ci -u root -- bash -s -- .*lanes" <<<"$LOG" && [ $RC -eq 0 ]'
check "setup: provisioning script reaches stdin" '[ -s "$STUB_LOG.stdin" ]'
check "setup: terminates the distro after provisioning" 'grep -q -- "--terminate rig-ci" <<<"$LOG"'
check "setup: verifies as user lane" 'grep -q -- "-d rig-ci -u lane" <<<"$LOG"'
check "setup: order is install, provision, terminate, verify" '[ "$(grep -n -- "--install" <<<"$LOG" | head -1 | cut -d: -f1)" -lt "$(grep -n -- "bash -s" <<<"$LOG" | head -1 | cut -d: -f1)" ] && [ "$(grep -n -- "bash -s" <<<"$LOG" | head -1 | cut -d: -f1)" -lt "$(grep -n -- "--terminate" <<<"$LOG" | head -1 | cut -d: -f1)" ] && [ "$(grep -n -- "--terminate" <<<"$LOG" | head -1 | cut -d: -f1)" -lt "$(grep -n -- "-u lane" <<<"$LOG" | tail -1 | cut -d: -f1)" ]'

list_plain rig-ci other; run setup
check "setup, distro present: no install" '! grep -q -- "--install" <<<"$LOG" && grep -q -- "bash -s" <<<"$LOG" && [ $RC -eq 0 ]'

list_plain rig-ci-test; run setup
check "setup, only prefix-named rig-ci-test listed: still installs rig-ci" 'grep -q -- "--install Ubuntu-24.04 --name rig-ci --no-launch" <<<"$LOG"'

list_utf16 rig-ci Ubuntu; run setup
check "setup, UTF-16 + CRLF list containing rig-ci: no install" '! grep -q -- "--install" <<<"$LOG" && grep -q -- "bash -s" <<<"$LOG"'
check "UTF-16 fixture really has NUL bytes" '[ "$(tr -cd "\000" < "$STUB_LIST" | wc -c)" -gt 0 ] || [ "$(tr -cd "\r" < "$STUB_LIST" | wc -c)" -gt 0 ]'

list_utf16 rig-ci-test; run setup
check "setup, UTF-16 list with only rig-ci-test: installs rig-ci" 'grep -q -- "--install Ubuntu-24.04 --name rig-ci --no-launch" <<<"$LOG"'

list_plain other; run --distro mine setup
check "--distro NAME overrides the default" 'grep -q -- "--install Ubuntu-24.04 --name mine --no-launch" <<<"$LOG" && grep -q -- "--terminate mine" <<<"$LOG"'
list_plain other; RIG_CI_DISTRO=envd run setup
check "RIG_CI_DISTRO sets the distro" 'grep -q -- "--name envd" <<<"$LOG"'
list_plain other; RIG_CI_DISTRO=envd run --distro flagd setup
check "--distro wins over RIG_CI_DISTRO (suspected: precedence unspecified)" 'grep -q -- "--name flagd" <<<"$LOG"'
list_plain other; RIG_CI_LANES_DIR=mylanes run setup
check "RIG_CI_LANES_DIR is passed to provisioning" 'grep -q -- "bash -s -- .*mylanes" <<<"$LOG"'

# --- clean
list_plain rig-ci
for bad in '' '..' '.' 'a/b' '-rf' '../x' '.hidden' 'a b' 'a;b'; do
  run clean "$bad"
  check "clean rejects lane '$bad': exit 2, no rm" '[ $RC -eq 2 ] && ! grep -q "rm -rf" <<<"$LOG"'
done
run clean; check "clean with no lane exits 2, no rm" '[ $RC -eq 2 ] && ! grep -q "rm -rf" <<<"$LOG"'

run clean lane-1.a_b
check "clean valid lane: rm -rf as user lane on /lanes/<lane>" '[ $RC -eq 0 ] && grep -q -- "-d rig-ci -u lane -- bash -c" <<<"$LOG" && grep -q "rm -rf -- .*lanes/lane-1.a_b" <<<"$LOG"'
check "clean: prunes docker containers as lane" 'grep -q "docker container prune -f" <<<"$LOG"'
RIG_CI_LANES_DIR=mylanes run clean x1
check "clean honours RIG_CI_LANES_DIR" 'grep -q "rm -rf -- .*mylanes/x1" <<<"$LOG"'

STUB_FAIL_ON="docker" run clean x2
check "clean: failing docker prune still exits 0" '[ $RC -eq 0 ] && grep -q "rm -rf" <<<"$LOG"'

list_plain rig-ci-test; run clean x3
check "clean, distro absent (prefix-only listed): exit 1, no rm" '[ $RC -eq 1 ] && ! grep -q "rm -rf" <<<"$LOG"'
list_plain; run clean x3
check "clean, empty distro list: exit 1" '[ $RC -eq 1 ]'
list_utf16 rig-ci; run clean x4
check "clean, UTF-16 + CRLF list with rig-ci: proceeds" '[ $RC -eq 0 ] && grep -q "rm -rf -- .*lanes/x4" <<<"$LOG"'

# --- teardown
list_plain rig-ci; run teardown
check "teardown without --yes: exit 2, no unregister" '[ $RC -eq 2 ] && ! grep -q -- "--unregister" <<<"$LOG"'
run teardown --yes
check "teardown --yes, distro present: unregisters rig-ci" '[ $RC -eq 0 ] && grep -q -- "--unregister rig-ci" <<<"$LOG"'
list_plain other rig-ci-test; run teardown --yes
check "teardown --yes, distro absent: exit 0, no unregister" '[ $RC -eq 0 ] && ! grep -q -- "--unregister" <<<"$LOG"'
list_utf16 rig-ci; run teardown --yes
check "teardown --yes, UTF-16 + CRLF list: unregisters" 'grep -q -- "--unregister rig-ci" <<<"$LOG"'
list_plain rig-ci; run --distro mine teardown --yes
check "teardown --yes with --distro absent from list: no unregister of rig-ci" '! grep -q -- "--unregister rig-ci" <<<"$LOG"'

[ "$fails" -eq 0 ] && echo "all passed" || echo "$fails failed"
exit $((fails>0))
