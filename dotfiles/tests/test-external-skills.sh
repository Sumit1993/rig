#!/bin/bash
# rig_skill_guard and install-external-skills.sh against a local fixture git repo; no network.
# Evidence: a hand-installed global skill shipped unrendered {{placeholders}}, lacked its reference/
# folder, had a folder name differing from its frontmatter name, and carried a stray script.
set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
D="$ROOT/dotfiles"
fails=0; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
check() { if eval "$2"; then echo "PASS: $1"; else echo "FAIL: $1"; fails=$((fails+1)); fi; }
. "$D/build-lib.sh"

# --- rig_skill_guard
mkgood() { # <dir>: a sound skill named after its dir
  local d=$1 n; n=$(basename "$d"); mkdir -p "$d/reference" "$d/scripts"
  printf -- '---\nname: %s\ndescription: fixture\n---\nSee [clarify](reference/clarify.md) and reference/clarify.md, run scripts/run.sh.\n' "$n" > "$d/SKILL.md"
  echo "# clarify" > "$d/reference/clarify.md"; echo "echo ok" > "$d/scripts/run.sh"
}
guard() { type rig_skill_guard >/dev/null 2>&1 || { GRC=127; GERR="rig_skill_guard undefined"; return; }
  rig_skill_guard "$1" 2>"$T/gerr" >/dev/null; GRC=$?; GERR=$(cat "$T/gerr"); }

mkdir -p "$T/g"; mkgood "$T/g/good"
guard "$T/g/good"; check "guard: a sound skill passes silently" '[ $GRC -eq 0 ] && [ -z "$GERR" ]'

mkgood "$T/g/nofile"; rm "$T/g/nofile/SKILL.md"
guard "$T/g/nofile"; check "guard: no SKILL.md fails" '[ $GRC -ne 0 ] && [ $GRC -ne 127 ] && grep -q "SKILL.md" <<<"$GERR"'
check "guard: messages start with 'guard <dir>:'" 'grep -q "^guard $T/g/nofile:" <<<"$GERR"'

mkgood "$T/g/folder"; sed -i 's/^name: .*/name: impeccable/' "$T/g/folder/SKILL.md"
guard "$T/g/folder"; check "guard: frontmatter name differing from the dir fails, naming 'name'" '[ $GRC -ne 0 ] && [ $GRC -ne 127 ] && grep -q "name" <<<"$GERR" && grep -q "^guard $T/g/folder:" <<<"$GERR"'

mkgood "$T/g/ph"; echo 'run {{scripts_path}}/x with {{model}}' >> "$T/g/ph/reference/clarify.md"
guard "$T/g/ph"; check "guard: a {{placeholder}} in a nested .md fails, naming 'placeholder'" '[ $GRC -ne 0 ] && [ $GRC -ne 127 ] && grep -q "placeholder" <<<"$GERR"'

mkgood "$T/g/ph2"; echo '{{model}}' >> "$T/g/ph2/SKILL.md"
guard "$T/g/ph2"; check "guard: a {{placeholder}} in SKILL.md fails" '[ $GRC -ne 0 ] && [ $GRC -ne 127 ] && grep -q "placeholder" <<<"$GERR"'

mkgood "$T/g/link"; echo 'Also [gone](reference/gone.md).' >> "$T/g/link/SKILL.md"
guard "$T/g/link"; check "guard: a missing relative markdown link fails with 'missing' and the path" '[ $GRC -ne 0 ] && [ $GRC -ne 127 ] && grep -q "missing" <<<"$GERR" && grep -q "reference/gone.md" <<<"$GERR"'

mkgood "$T/g/ref"; echo 'Read references/api.md first.' >> "$T/g/ref/SKILL.md"
guard "$T/g/ref"; check "guard: a missing references/ path fails" '[ $GRC -ne 0 ] && [ $GRC -ne 127 ] && grep -q "missing" <<<"$GERR" && grep -q "references/api.md" <<<"$GERR"'

mkgood "$T/g/scr"; echo 'Run scripts/absent.sh now.' >> "$T/g/scr/SKILL.md"
guard "$T/g/scr"; check "guard: a missing scripts/ path fails" '[ $GRC -ne 0 ] && [ $GRC -ne 127 ] && grep -q "missing" <<<"$GERR" && grep -q "scripts/absent.sh" <<<"$GERR"'

mkgood "$T/g/ast"; echo 'Use assets/logo.png here.' >> "$T/g/ast/SKILL.md"
guard "$T/g/ast"; check "guard: a missing assets/ path fails" '[ $GRC -ne 0 ] && [ $GRC -ne 127 ] && grep -q "assets/logo.png" <<<"$GERR"'

mkgood "$T/g/multi"; sed -i 's/^name: .*/name: other/' "$T/g/multi/SKILL.md"; echo '{{x}} [a](reference/nope.md)' >> "$T/g/multi/SKILL.md"
guard "$T/g/multi"; check "guard: one stderr line per problem" '[ $GRC -ne 0 ] && [ "$(grep -c "^guard $T/g/multi:" <<<"$GERR")" -ge 3 ]'

mkgood "$T/g/notpath"
cat >> "$T/g/notpath/SKILL.md" <<'MD'
Run .claude/skills/x/scripts/run and ~/.agents/skills/x/reference/y.md.
Pick reference/<command>.md for the command.
See [web](https://example.com/a.md), [web2](http://example.com/b.md), [here](#anchor), [me](mailto:a@b.c).
MD
guard "$T/g/notpath"; check "guard: slash-preceded paths, <angle> text, http, #anchor and mailto links are not references" '[ $GRC -eq 0 ] && [ -z "$GERR" ]'

# --- installer against a local fixture repo
if command -v cygpath >/dev/null 2>&1; then TW=$(cygpath -m "$T"); else TW=$T; fi
BASE="file:///${TW#/}/urlbase/"
REPO="$T/urlbase/owner/repo"; mkdir -p "$REPO"
git_() { git -C "$REPO" -c user.name=t -c user.email=t@t -c commit.gpgsign=false "$@"; }
git_ init -q 2>/dev/null; git_ config core.autocrlf false
for r in claude agents; do mkgood "$REPO/$r/fixture"; done
git_ add -A && git_ commit -qm good && GOOD=$(git_ rev-parse HEAD)
for r in claude agents; do
  printf -- '---\nname: fixture\ndescription: template\n---\nRun {{scripts_path}} with {{model}}. See reference/clarify.md\n' > "$REPO/$r/fixture/SKILL.md"
done
git_ add -A && git_ commit -qm template && BAD=$(git_ rev-parse HEAD)

mkman() { # <sha> [replaces-json]
  jq -n --arg c "$1" --argjson rep "${2:-[]}" '{skills:{fixture:{repo:"owner/repo",commit:$c,
    dests:{claude:"claude/fixture",agents:"agents/fixture"},replaces:$rep}}}' > "$M"
}
newenv() { E="$T/env-$1"; SH="$E/home"; DD="$E/data"; M="$E/manifest.json"; mkdir -p "$SH/.claude/skills" "$SH/.agents/skills" "$DD"; }
inst() { # [--check]: sets OUT (stdout+stderr), ERR (stderr), RC
  OUT=$(RIG_EXTERNAL_MANIFEST="$M" RIG_SKILL_HOME="$SH" RIG_DATA_DIR="$DD" RIG_EXTERNAL_URL_BASE="$BASE" \
    bash "$D/install-external-skills.sh" "$@" 2>"$T/ierr"); RC=$?; ERR=$(cat "$T/ierr"); OUT="$OUT"$'\n'"$ERR"
}
snap() { (cd "$1" && find . | sort && find . -type f -print0 | sort -z | xargs -0 cksum) 2>/dev/null; }

newenv ok; mkman "$GOOD"; inst
check "install exits 0" '[ $RC -eq 0 ]'
check "install writes both roots" '[ -f "$SH/.claude/skills/fixture/SKILL.md" ] && [ -f "$SH/.agents/skills/fixture/SKILL.md" ] && [ -f "$SH/.agents/skills/fixture/reference/clarify.md" ]'
S="$SH/.claude/skills/fixture/.rig-skill.json"
check "stamp records repo, commit, path" 'jq -e --arg c "$GOOD" ".repo == \"owner/repo\" and .commit == \$c and .path == \"claude/fixture\"" "$S" >/dev/null'
check "stamp holds only repo, commit, path" 'jq -e "keys == [\"commit\",\"path\",\"repo\"]" "$S" >/dev/null'
check "the agents stamp carries its own path" 'jq -e ".path == \"agents/fixture\"" "$SH/.agents/skills/fixture/.rig-skill.json" >/dev/null'
inst --check; check "--check is clean after install" '[ $RC -eq 0 ] && ! grep -q "DRIFT:" <<<"$OUT"'
before=$(snap "$E"); inst; after=$(snap "$E")
check "re-running the same commit is idempotent (exit 0, tree unchanged)" '[ $RC -eq 0 ] && [ "$before" = "$after" ]'

echo x > "$SH/.claude/skills/fixture/stray.txt"
inst --check; check "an extra file is neither drift nor a NOTE" '[ $RC -eq 0 ] && ! grep -q "NOTE:" <<<"$OUT" && ! grep -q "DRIFT:" <<<"$OUT"'
echo edit >> "$SH/.agents/skills/fixture/reference/clarify.md"
inst --check; check "--check no longer compares file contents (an edited upstream file that still passes the guard is clean)" '[ $RC -eq 0 ] && ! grep -q "DRIFT:" <<<"$OUT"'
rm "$SH/.claude/skills/fixture/stray.txt"; inst; inst --check

mkdir -p "$SH/.agents/skills/junk"; printf -- '---\nname: junk\ndescription: x\n---\n{{oops}}\n' > "$SH/.agents/skills/junk/SKILL.md"
mkgood "$SH/.claude/skills/fine"
inst --check; check "an unmanaged broken skill is a WARN and exit stays 0" '[ $RC -eq 0 ] && grep -q "WARN:" <<<"$OUT" && grep -q junk <<<"$OUT" && ! grep -q "DRIFT:" <<<"$OUT"'
check "an unmanaged sound skill draws no WARN" '! grep "WARN:" <<<"$OUT" | grep -q fine'
rm -rf "$SH/.agents/skills/junk" "$SH/.claude/skills/fine"

driftcase() { # <label> <mutate-cmd>: mutate the clean install, check, restore from a copy
  rm -rf "$E/save"; cp -a "$SH" "$E/save"
  eval "$2"; before=$(snap "$E"); inst --check; after=$(snap "$E")
  check "DRIFT: $1" '[ $RC -eq 1 ] && grep -q "DRIFT:" <<<"$OUT"'
  check "--check changed nothing ($1)" '[ "$before" = "$after" ]'
  rm -rf "$SH"; mv "$E/save" "$SH"
}
driftcase "a managed skill missing from a root" 'rm -rf "$SH/.agents/skills/fixture"'
driftcase "the stamp commit differs from the manifest" 'jq ".commit = \"$BAD\"" "$S" > "$E/s.tmp" && mv "$E/s.tmp" "$S"'
driftcase "the guard fails on the installed dir" 'echo "{{leak}}" > "$SH/.claude/skills/fixture/extra.md"'
driftcase "a guard-breaking edit to an installed SKILL.md" 'echo "{{x}}" >> "$SH/.claude/skills/fixture/SKILL.md"'
inst --check; check "state is clean again after the drift cases" '[ $RC -eq 0 ]'

echo "{{x}}" >> "$SH/.claude/skills/fixture/SKILL.md"
inst; check "install repairs a guard-broken installed copy (exit 0)" '[ $RC -eq 0 ]'
check "the repaired copy no longer holds the placeholder" '! grep -q "{{" "$SH/.claude/skills/fixture/SKILL.md"'
inst --check; check "--check is clean after the repair" '[ $RC -eq 0 ] && ! grep -q "DRIFT:" <<<"$OUT"'

mkman "$BAD"; before=$(snap "$SH"); inst
check "a guard failure exits 1 with ERROR on stderr" '[ $RC -eq 1 ] && grep -q "ERROR" <<<"$ERR"'
after=$(snap "$SH"); check "a guard failure leaves the previous good install untouched" '[ "$before" = "$after" ] && ! grep -rq "{{" "$SH/.claude/skills/fixture" "$SH/.agents/skills/fixture"'
newenv bad; mkman "$BAD"; inst
check "a bad commit on a fresh machine installs nothing and exits 1" '[ $RC -eq 1 ] && grep -q "ERROR" <<<"$ERR" && [ ! -e "$SH/.claude/skills/fixture" ] && [ ! -e "$SH/.agents/skills/fixture" ]'

# --- path shorthand and path "."
mkgood "$REPO/shared/fixture"; git_ add -A && git_ commit -qm shared && SHARED=$(git_ rev-parse HEAD)
newenv pth; jq -n --arg c "$SHARED" '{skills:{fixture:{repo:"owner/repo",commit:$c,path:"shared/fixture"}}}' > "$M"; inst
check "path shorthand installs exit 0" '[ $RC -eq 0 ]'
check "path shorthand installs the same folder to both roots" '[ -f "$SH/.claude/skills/fixture/SKILL.md" ] && [ -f "$SH/.agents/skills/fixture/SKILL.md" ] && [ -f "$SH/.claude/skills/fixture/reference/clarify.md" ] && [ -f "$SH/.agents/skills/fixture/reference/clarify.md" ]'
check "path shorthand stamps carry the path in both roots" 'jq -e ".path == \"shared/fixture\" and .commit == \"$SHARED\"" "$SH/.claude/skills/fixture/.rig-skill.json" >/dev/null && jq -e ".path == \"shared/fixture\"" "$SH/.agents/skills/fixture/.rig-skill.json" >/dev/null'
inst --check; check "--check is clean after a path shorthand install" '[ $RC -eq 0 ] && ! grep -q "DRIFT:" <<<"$OUT"'

RREPO="$T/urlbase/owner/rootskill"; mkdir -p "$RREPO"; mkgood "$RREPO"
git -C "$RREPO" init -q 2>/dev/null; git -C "$RREPO" config core.autocrlf false
git -C "$RREPO" -c user.name=t -c user.email=t@t -c commit.gpgsign=false add -A
git -C "$RREPO" -c user.name=t -c user.email=t@t -c commit.gpgsign=false commit -qm root; RC1=$(git -C "$RREPO" rev-parse HEAD)
newenv root; jq -n --arg c "$RC1" '{skills:{rootskill:{repo:"owner/rootskill",commit:$c,path:"."}}}' > "$M"; inst
check "path \".\" installs exit 0" '[ $RC -eq 0 ]'
check "path \".\" makes the repo root the skill in both roots" '[ -f "$SH/.claude/skills/rootskill/SKILL.md" ] && [ -f "$SH/.agents/skills/rootskill/SKILL.md" ] && [ -f "$SH/.claude/skills/rootskill/reference/clarify.md" ] && [ -f "$SH/.agents/skills/rootskill/scripts/run.sh" ]'
check "path \".\" stamp records path \".\"" 'jq -e ".path == \".\" and .repo == \"owner/rootskill\"" "$SH/.claude/skills/rootskill/.rig-skill.json" >/dev/null'
inst --check; check "--check is clean after a root-skill install" '[ $RC -eq 0 ] && ! grep -q "DRIFT:" <<<"$OUT"'

newenv rep; mkman "$GOOD" '["old-dir"]'; inst
mkdir -p "$SH/.claude/skills/old-dir" "$SH/.agents/skills/old-dir"
echo 'old' > "$SH/.claude/skills/old-dir/delete-old-posts.js"; echo 'old2' > "$SH/.agents/skills/old-dir/keep-me.js"
inst --check; check "--check flags a replaces dir still present" '[ $RC -eq 1 ] && grep -q "DRIFT:.*old-dir" <<<"$OUT"'
rm -rf "$SH/.claude/skills/fixture"; mkdir -p "$SH/.claude/skills/fixture"; echo 'hand' > "$SH/.claude/skills/fixture/hand-made.js"
inst
check "install with replaces and an unstamped dir exits 0" '[ $RC -eq 0 ]'
check "replaces dirs are gone from both roots" '[ ! -e "$SH/.claude/skills/old-dir" ] && [ ! -e "$SH/.agents/skills/old-dir" ]'
check "replaced dirs are backed up under external-backups with contents" '[ -n "$(find "$DD/external-backups" -name delete-old-posts.js 2>/dev/null)" ] && [ -n "$(find "$DD/external-backups" -name keep-me.js 2>/dev/null)" ]'
check "the unstamped pre-existing dir is backed up, not deleted" '[ -n "$(find "$DD/external-backups" -name hand-made.js 2>/dev/null)" ]'
check "the unstamped dir is replaced by the stamped install" '[ -f "$SH/.claude/skills/fixture/.rig-skill.json" ] && [ ! -e "$SH/.claude/skills/fixture/hand-made.js" ]'
inst --check; check "--check is clean after the replace install" '[ $RC -eq 0 ]'

# --- skill groups: "groups" members folded into one routed skill under references/<member>/
mkgood "$REPO/grouped/fixture"; echo 'support' > "$REPO/grouped/fixture/extra.txt"
git_ add -A && git_ commit -qm g1 && G1=$(git_ rev-parse HEAD)
echo 'v2' >> "$REPO/grouped/fixture/reference/clarify.md"; git_ add -A && git_ commit -qm g2 && G2=$(git_ rev-parse HEAD)
echo '{{model}}' >> "$REPO/grouped/fixture/reference/clarify.md"; git_ add -A && git_ commit -qm g3 && G3=$(git_ rev-parse HEAD)

mkgroup() { # <commit> [repo] [path]: manifest holding one group, plus the router template beside it
  jq -n --arg c "$1" --arg r "${2:-owner/repo}" --arg p "${3:-grouped/fixture}" \
    '{skills:{},groups:{"home-design":{members:{fixture:{repo:$r,commit:$c,path:$p}}}}}' > "$M"
}
mktpl() { mkdir -p "$E/groups"; printf -- '---\nname: home-design\ndescription: router\n---\nRead [fixture](references/fixture/guide.md).\n' > "$E/groups/home-design.md"; }
every() { local r; for r in "$SH/.claude/skills" "$SH/.agents/skills"; do R=$r; G=$r/home-design; eval "$1" || return 1; done; } # <expr using $R, $G>
kept() { before=$(snap "$SH"); inst; after=$(snap "$SH"); }

newenv grp; mkgroup "$G1"; mktpl; inst
check "group: install exits 0" '[ $RC -eq 0 ]'
check "group: router is the template, in both roots" 'every "cmp -s \"$E/groups/home-design.md\" \"\$G/SKILL.md\""'
check "group: member SKILL.md is routed as references/fixture/guide.md" 'every "cmp -s \"$REPO/grouped/fixture/SKILL.md\" \"\$G/references/fixture/guide.md\""'
check "group: supporting files are preserved" 'every "[ -f \"\$G/references/fixture/reference/clarify.md\" ] && [ -f \"\$G/references/fixture/scripts/run.sh\" ] && [ -f \"\$G/references/fixture/extra.txt\" ]"'
check "group: one discoverable SKILL.md per root, no standalone member" 'every "[ \"\$(find \"\$R\" -name SKILL.md | wc -l)\" -eq 1 ] && [ -f \"\$G/SKILL.md\" ] && [ ! -e \"\$R/fixture\" ]"'
inst --check; check "group: --check is clean after install" '[ $RC -eq 0 ] && ! grep -Eq "DRIFT:|WARN:" <<<"$OUT"'
before=$(snap "$E"); inst; after=$(snap "$E")
check "group: re-running is idempotent" '[ $RC -eq 0 ] && [ -f "$SH/.claude/skills/home-design/SKILL.md" ] && [ "$before" = "$after" ]'

gdrift() { # <label> <mutate-cmd>: --check reports it read-only, install repairs it
  eval "$2"; before=$(snap "$E"); inst --check; after=$(snap "$E")
  check "group DRIFT: $1" '[ $RC -eq 1 ] && grep -q "DRIFT:.*home-design" <<<"$OUT"'
  check "group: --check changed nothing ($1)" '[ "$before" = "$after" ]'
  inst; local irc=$RC; inst --check
  check "group: install repairs it ($1)" '[ $irc -eq 0 ] && [ $RC -eq 0 ] && every "[ -f \"\$G/SKILL.md\" ] && [ -f \"\$G/references/fixture/guide.md\" ]"'
}
gdrift "missing from one root" 'rm -rf "$SH/.agents/skills/home-design"'
gdrift "routed guide deleted" 'rm -f "$SH/.claude/skills/home-design/references/fixture/guide.md"'
gdrift "member support file deleted after install" 'rm -f "$SH/.agents/skills/home-design/references/fixture/reference/clarify.md"'
check "group: the deleted support file is restored" 'every "[ -f \"\$G/references/fixture/reference/clarify.md\" ]"'
gdrift "member commit moved in the manifest" 'mkgroup "$G2"'
check "group: the upgrade installs the new member content" 'every "grep -q v2 \"\$G/references/fixture/reference/clarify.md\""'
gdrift "router template edited" 'echo "More routing." >> "$E/groups/home-design.md"'
check "group: the edited template is installed" 'every "grep -q \"More routing\" \"\$G/SKILL.md\""'

mkgroup "$G3"; kept
check "group: a member failing the guard exits 1" '[ $RC -eq 1 ] && grep -q "ERROR" <<<"$ERR"'
check "group: and the previous install is preserved" '[ -f "$SH/.claude/skills/home-design/SKILL.md" ] && [ "$before" = "$after" ]'
mkgroup "$G2" owner/repo grouped/absent; kept
check "group: a member path missing upstream exits 1, previous preserved" '[ $RC -eq 1 ] && [ -f "$SH/.claude/skills/home-design/SKILL.md" ] && [ "$before" = "$after" ]'
mkgroup "$G2"; echo 'See [gone](references/fixture/absent.md).' >> "$E/groups/home-design.md"; kept
check "group: a router link to missing support exits 1, previous preserved" '[ $RC -eq 1 ] && grep -q "absent.md" <<<"$ERR" && [ -f "$SH/.claude/skills/home-design/SKILL.md" ] && [ "$before" = "$after" ]'
newenv grpmiss; mkgroup "$G1"; mktpl; echo 'See [gone](references/fixture/absent.md).' >> "$E/groups/home-design.md"; inst
check "group: missing support on a fresh machine installs nothing" '[ $RC -eq 1 ] && every "[ ! -e \"\$G\" ]"'

FREPO="$T/urlbase/owner/solo"; mkdir -p "$FREPO"; printf -- '---\nname: fixture\ndescription: solo\n---\nNo support files.\n' > "$FREPO/SKILL.md"; echo 'not wanted' > "$FREPO/README.md"
git -C "$FREPO" init -q 2>/dev/null; git -C "$FREPO" config core.autocrlf false
git -C "$FREPO" -c user.name=t -c user.email=t@t -c commit.gpgsign=false add -A
git -C "$FREPO" -c user.name=t -c user.email=t@t -c commit.gpgsign=false commit -qm solo; SOLO=$(git -C "$FREPO" rev-parse HEAD)
newenv grproot; mkgroup "$SOLO" owner/solo SKILL.md; mktpl; inst
check "group: path \"SKILL.md\" installs exit 0" '[ $RC -eq 0 ]'
check "group: path \"SKILL.md\" extracts only the repo root file, as guide.md" 'every "[ \"\$(cd \"\$G/references/fixture\" && find . -type f ! -name .rig-skill.json)\" = ./guide.md ] && cmp -s \"$FREPO/SKILL.md\" \"\$G/references/fixture/guide.md\""'

# --- a swap must not lose the old copy or another run's staging
newenv grpbak; mkgroup "$G1"; mktpl; echo x > "$DD/external-backups"
every 'mkdir -p "$G" && echo hand > "$G/hand-made.js"'; inst
check "group: a failed backup exits 1 and the old dir stays installed" '[ $RC -eq 1 ] && every "[ -f \"\$G/hand-made.js\" ]"'

for kind in group skill; do
  newenv "stage-$kind"; if [ $kind = group ]; then mkgroup "$G1"; mktpl; else mkman "$GOOD"; fi
  every 'mkdir -p "$R/.rig-stage" && echo other > "$R/.rig-stage/other-run"'; inst
  check "$kind: install leaves another run's .rig-stage marker" '[ $RC -eq 0 ] && every "[ -f \"\$R/.rig-stage/other-run\" ]"'
done

if ln -s gerr "$T/probe" 2>/dev/null && [ -L "$T/probe" ]; then
  mkgood "$REPO/linked/fixture"; ln -s clarify.md "$REPO/linked/fixture/reference/alias.md"
  git_ add -A && git_ commit -qm linked && LINKED=$(git_ rev-parse HEAD)
  newenv grplink; mkgroup "$LINKED" owner/repo linked/fixture; mktpl; inst
  check "group: a member symlink installs as a symlink" '[ $RC -eq 0 ] && every "[ \"\$(readlink \"\$G/references/fixture/reference/alias.md\")\" = clarify.md ]"'
  gdrift "member symlink retargeted" 'ln -sfn ../scripts/run.sh "$SH/.claude/skills/home-design/references/fixture/reference/alias.md"'
  check "group: the symlink target is restored" 'every "[ \"\$(readlink \"\$G/references/fixture/reference/alias.md\")\" = clarify.md ]"'
else
  echo "SKIP: symlinks unsupported here"
fi

# --- a skill that moved from "skills" into a group: rig's standalone copy leaves, a person's own stays
mkmoved() { # <skills: none|fixture> <group commit>: the standalone "fixture" at G1, then grouped
  jq -n --arg k "$1" --arg s "$G1" --arg c "$2" '{skills:(if $k == "fixture" then {fixture:{repo:"owner/repo",commit:$s,path:"grouped/fixture"}} else {} end),
    groups:{"home-design":{members:{fixture:{repo:"owner/repo",commit:$c,path:"grouped/fixture"}}}}}' > "$M"
}
standalone() { jq -n --arg c "$G1" '{skills:{fixture:{repo:"owner/repo",commit:$c,path:"grouped/fixture"}}}' > "$M"; inst; }
roots() { local r; for r in "$SH/.claude/skills" "$SH/.agents/skills"; do R=$r; G=$r/home-design; eval "$1" || return 1; done; }
kept_copies() { find "$DD/external-backups" -type f -name .rig-skill.json 2>/dev/null | wc -l; }

newenv moved; standalone; mktpl; was=$(snap "$SH/.claude/skills/fixture"); mkmoved none "$G1"
before=$(snap "$E"); inst --check; after=$(snap "$E")
check "moved: --check before install reports the leftover in both roots" '[ $RC -eq 1 ] && roots "grep -q \"DRIFT:.*\$R/fixture \" <<<\"\$OUT\""'
check "moved: --check before install changes nothing" '[ "$before" = "$after" ]'
inst
check "moved: install exits 0 with the group in place" '[ $RC -eq 0 ] && roots "[ -f \"\$G/references/fixture/guide.md\" ]"'
check "moved: the standalone copy is gone from both roots" 'roots "[ ! -e \"\$R/fixture\" ]"'
check "moved: both copies sit in external-backups, content intact" '[ $(kept_copies) -eq 2 ] && for d in "$DD"/external-backups/*/fixture; do [ "$(snap "$d")" = "$was" ] || exit 1; done'
before=$(snap "$E"); inst; after=$(snap "$E")
check "moved: a second install changes nothing" '[ $RC -eq 0 ] && [ $(kept_copies) -eq 2 ] && [ "$before" = "$after" ]'
inst --check; check "moved: --check is clean afterwards" '[ $RC -eq 0 ] && ! grep -q "DRIFT:" <<<"$OUT"'

newenv leftover; standalone; cp -a "$SH/.claude/skills/fixture" "$E/copy"; mktpl; mkmoved none "$G1"; inst
cp -a "$E/copy" "$SH/.claude/skills/fixture"
inst --check; check "moved: a leftover beside a current group is DRIFT" '[ $RC -eq 1 ] && grep -q "DRIFT:.*\.claude/skills/fixture " <<<"$OUT"'
inst; check "moved: install retires a leftover beside a current group" '[ $RC -eq 0 ] && [ ! -e "$SH/.claude/skills/fixture" ]'

newenv own; mktpl; mkmoved none "$G1"; roots 'mkgood "$R/fixture"'; was=$(snap "$SH/.claude/skills/fixture"); inst
check "moved: an unstamped copy is never moved" '[ $RC -eq 0 ] && [ $(kept_copies) -eq 0 ] && roots "[ \"\$(snap \"\$R/fixture\")\" = \"\$was\" ]"'
inst --check; check "moved: an unstamped copy is no DRIFT" '[ $RC -eq 0 ] && ! grep -q "DRIFT:" <<<"$OUT"'

newenv both; standalone; mktpl; mkmoved fixture "$G1"; inst
check "moved: a member still listed under skills keeps its standalone copy" '[ $RC -eq 0 ] && [ $(kept_copies) -eq 0 ] && roots "[ -f \"\$R/fixture/.rig-skill.json\" ] && [ -f \"\$G/SKILL.md\" ]"'
inst --check; check "moved: and --check is clean with both" '[ $RC -eq 0 ] && ! grep -q "DRIFT:" <<<"$OUT"'

newenv nobuild; standalone; mktpl; mkmoved none "$G3"; before=$(snap "$SH"); inst; after=$(snap "$SH")
check "moved: a group that fails to build leaves the standalone copy" '[ $RC -eq 1 ] && [ "$before" = "$after" ] && [ $(kept_copies) -eq 0 ]'

newenv noswap; standalone; mktpl; mkmoved none "$G1"; roots 'mkdir "$R/.rig-lock-home-design"'; inst
check "moved: a group that cannot be put in place leaves the standalone copy" '[ $RC -eq 1 ] && [ $(kept_copies) -eq 0 ] && roots "[ -f \"\$R/fixture/SKILL.md\" ] && [ ! -e \"\$G\" ]"'

[ "$fails" -eq 0 ] && echo "all external-skills tests passed"; exit "$fails"
