#!/bin/bash
# ai-context-sweep.sh deletes only folders of closed issues and empty ones, and only with --delete.
set -u
SWEEP="$(cd "$(dirname "$0")/.." && pwd)/ai-context-sweep.sh"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
fails=0; R=$T/ctx
check() { if eval "$2"; then echo "PASS: $1"; else echo "FAIL: $1"; fails=$((fails+1)); fi; }
mkdir -p "$T/bin" "$R/empty"
cat > "$T/bin/gh" <<'GH'
#!/bin/bash
for a in "$@"; do case "$a" in
  1) echo '{"state":"CLOSED","closedAt":"2026-01-01T00:00:00Z"}'; exit 0 ;;
  2) echo '{"state":"OPEN","closedAt":null}'; exit 0 ;;
esac; done
exit 1
GH
chmod +x "$T/bin/gh"
for d in myrepo/1-closed myrepo/2-open myrepo/3-missing dup/1-closed state backups; do mkdir -p "$R/$d"; echo x > "$R/$d/note.md"; done
echo x > "$R/loose.txt"
echo '{"o/myrepo": {}, "a/dup": {}, "b/dup": {}}' > "$T/meta.json"
export PATH="$T/bin:$PATH" AI_CONTEXT_ROOT="$R" RIG_REPO_META="$T/meta.json"

before=$(cd "$R" && find . | sort)
bash "$SWEEP" >/dev/null 2>&1
check "without --delete nothing goes" '[ "$(cd "$R" && find . | sort)" = "$before" ]'
bash "$SWEEP" --delete >/dev/null 2>&1
check "closed and empty folders go" '[ ! -e "$R/myrepo/1-closed" ] && [ ! -e "$R/empty" ]'
for d in myrepo/2-open myrepo/3-missing dup/1-closed state backups; do check "$d stays" '[ -f "$R/$d/note.md" ]'; done
check "a loose file stays" '[ -f "$R/loose.txt" ]'
exit "$fails"
