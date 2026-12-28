"""What a pull request's own body claims, held against what GitHub, Git and this machine's session logs show. Used by merge-line.py.

It proves that every changed file is accounted for and that UI evidence exists and is current. Whether a reason is good,
or a screen looks right, is for the person who clears: the totals are printed for them.
"""
import base64, fnmatch, json, os, posixpath, re, subprocess
from pathlib import Path
from urllib.parse import unquote

HOME = Path.home()
KINDS = ("move", "paths", "edit", "new", "remove")
UI = re.compile(r"(?<!\.test)(?<!\.spec)(?<!\.stories)\.(tsx|jsx|vue|svelte|astro|css|scss|less|html|swift)$", re.I)
IMPORT = re.compile(r"""^(\s*(?:import\b|export\b|\}\s*from\b|[\w\s{},:]*=\s*(?:await\s+)?(?:require|import)\()[^"']*)(["'])(\.[^"']*)\2([\s;)]*(?:\.\w+;?)?\s*)$""")
MOVES = r"\s*\w+(\([^)]*\))?!?:\s*(mov|renam|relocat|reorgani[sz]|restructur)(e|es|ed|ing)?\b"
PICTURE = re.compile(rb"\x89PNG\r\n|\xff\xd8\xff|GIF8|RIFF....WEBP", re.S)
WRITES = r"\bsed\b[^|;]* -\w*i|write_text|writeFile|WriteAll|\.write\(|Set-Content|Out-File|\btee\b"


def section(body, name):
    m = re.search(rf"^#+[ \t]*{name}\b[^\n]*\n(.*?)(?=^#{{1,2}}[ \t]|\Z)", body or "", re.M | re.S | re.I)
    return m[1] if m else None


# --- every changed file ---

def stem(path): return re.sub(r"/index$", "", re.sub(r"(\.d)?\.([cm]?[jt]sx?|vue|svelte)$", "", path))


def only_paths(f, moves):
    """Whether a file changes nothing but relative imports, in place, and each one still reaches the same file after the moves."""
    def target(name, spec): return stem(posixpath.normpath(posixpath.join(posixpath.dirname(name), spec)))
    runs = re.findall(r"((?:^-.*\n)+)((?:^\+.*\n)*)|((?:^\+.*\n)+)", re.sub(r"^\\.*\n", "", (f.get("patch") or "") + "\n", flags=re.M), re.M)
    for gone, come, alone in runs:
        gone, come = gone.splitlines(), come.splitlines()
        if alone or len(gone) != len(come): return False
        for a, b in zip(gone, come):
            a, b = IMPORT.match(a[1:]), IMPORT.match(b[1:])
            if not a or not b or (a[1], a[4]) != (b[1], b[4]): return False
            old = target(f.get("previous_filename") or f["filename"], a[3])
            if moves.get(old, old) != target(f["filename"], b[3]): return False
    return bool(runs)


def kinds(f, moves):
    """The kinds a changed file may be listed as; the first is what it is."""
    if f["status"] == "renamed" and not f["changes"]: return ("move",)
    if f["status"] in ("added", "copied"): return ("new",)
    if f["status"] == "removed": return ("remove",)
    return ("paths", "edit") if only_paths(f, moves) else ("edit",)


def from_git(base, head):
    """The whole list from this checkout, in GitHub's shape: GitHub stops at 3,000 files. None without both commits."""
    def git(*a):
        r = subprocess.run(["git", "-c", "core.quotePath=false", *a], capture_output=True, timeout=300, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return r.stdout.decode("utf-8", "replace").replace("\r\n", "\n") if r.returncode == 0 else None
    at = git("merge-base", base, head)
    if not at: return None
    diff = lambda *a: git("diff", "-M", "-l5000", "--no-ext-diff", "--no-textconv", "--no-color", *a, at.strip(), head)
    status, counts, text = diff("--name-status", "-z"), diff("--numstat", "-z"), diff("-U0", "--src-prefix=a/", "--dst-prefix=b/")
    if None in (status, counts, text): return None
    names, sums, out = iter(status.split("\0")), iter(counts.split("\0")), []
    patches = re.split(r"^diff --git .*\n", text, flags=re.M)[1:]
    for patch, code in zip(patches, names):
        old = next(names) if code[0] in "RC" else None
        add, less, name = next(sums).split("\t")
        if not name: next(sums), next(sums)
        name, n = next(names), [int(x) if x.isdigit() else 1 for x in (add, less)]  # a binary file has no line counts
        out.append({"filename": name, "previous_filename": old, "status": {"A": "added", "C": "copied", "D": "removed", "R": "renamed"}.get(code[0], "modified"),
                    "additions": n[0], "deletions": n[1], "changes": sum(n), "patch": patch.partition("\n@@")[2]})
        if code == "R100": out[-1]["changes"] = 0
    return out if len(out) == len(patches) and next(names) == "" else None


def scope(pr, body, files):
    """Every changed file under a line of `## Scope`: for a refactor, a mostly-moved PR, one that has the section, and one
    called a move or a chore that moves files and also does something else."""
    moves = {stem(f["previous_filename"]): stem(f["filename"]) for f in files if f["status"] == "renamed"}
    text, moved = section(body, "Scope"), sum(kinds(f, moves) == ("move",) for f in files)
    if text is None:
        mixed = any(f["status"] in ("renamed", "removed") for f in files) and any(not {"move", "paths"} & set(kinds(f, moves)) for f in files)
        named = re.match(MOVES, pr["title"], re.I) or re.match(r"\s*chore\b", pr["title"], re.I) and moves
        if not re.match(r"\s*refactor\b", pr["title"], re.I) and moved <= len(files) - moved and not (mixed and named): return [], []
        return [f"It moves or restructures code and has no `## Scope`. List every change as `- <{'|'.join(KINDS)}>: `path/**`, because ...`."], []
    out, notes, left = [], [], [(f, kinds(f, moves)) for f in files]
    for line in re.findall(rf"^\s*[-*] +((?:{'|'.join(KINDS)}):.*)$", text, re.M | re.I):
        kind, globs = line.split(":")[0].lower(), re.findall(r"`([^`]+)`", line.split("because")[0])
        if not globs or any(re.search(r"[*?\[]", g.split("/")[0]) for g in globs): out.append(f"Name a folder or a file in: {line}"); continue
        if kind in ("edit", "new", "remove") and not re.search(r"\bbecause\s+\w+", line): out.append(f"Say why (`because ...`) in: {line}"); continue
        hit = [x for x in left if kind in x[1] and any(fnmatch.fnmatchcase(x[0]["filename"], g) for g in globs)]
        names = {f["filename"] for f, _ in hit}
        left = [x for x in left if x[0]["filename"] not in names]
        notes.append(f"{len(hit)} files, +{sum(f['additions'] for f, _ in hit)} -{sum(f['deletions'] for f, _ in hit)}: {line}")
        if not hit: out.append(f"Matches no change: {line}")
    page = lambda name: {"routes", "pages", "app", "screens"} & set((name or "").split("/")[:-1])
    if new := [f["filename"] for f in files if f["status"] == "renamed" and page(f["filename"]) and not page(f["previous_filename"])]:
        notes.append(f"INSPECT: {len(new)} moved into a routes or pages folder, which can add a page without changing a line: {', '.join(new[:5])}")
    for f, k in left[:20]: out.append(f"Not in `## Scope`: {k[0]} {f['filename']} (+{f['additions']} -{f['deletions']})")
    if len(left) > 20: out.append(f"... and {len(left) - 20} more files.")
    return out, notes


# --- UI evidence ---

def session_log(ident):
    if not re.fullmatch(r"[\w-]{8,}", ident or ""): return None
    return next((f for d, g in ((".claude/projects", f"*/{ident}.jsonl"), (".codex/sessions", f"**/rollout-*{ident}.jsonl")) for f in (HOME / d).glob(g)), None)


def writes(name, text, ui):
    """Whether a tool call changes one of these files; reading one, or `2>/dev/null`, does not."""
    if name in ("Edit", "Write", "MultiEdit"): return any(f in text for f in ui)
    if name not in ("Bash", "PowerShell", "exec"): return False
    into = "|".join(map(re.escape, ui))
    return bool(re.search(rf"(>|\*\*\* (Add|Update) File:)\s*[^\s|;&<>]*({into})", text) or re.search(WRITES, text) and re.search(into, text))


def loaded_late(log, ui):
    """The design skills that session had not loaded when it first wrote one of these files; None when it wrote none."""
    need = {"frontend"} | ({"impeccable"} if any((HOME / d / "skills" / "impeccable").exists() for d in (".claude", ".codex", ".agents")) else set())
    for line in log.read_text("utf-8", "replace").splitlines():
        try: row = json.loads(line)
        except ValueError: continue
        said = (row.get("message") or {}).get("content") if isinstance(row.get("message"), dict) else None
        calls = [(c.get("name"), c.get("input") or {}) for c in said if isinstance(c, dict) and c.get("type") == "tool_use"] if isinstance(said, list) else []
        p = row.get("payload") or {}
        if p.get("type") in ("function_call", "custom_tool_call"): calls.append(("exec", p.get("arguments") or p.get("input") or ""))
        for name, given in calls:
            text = re.sub(r"[\\/]+", "/", json.dumps(given))
            if name == "Skill": need.discard(str(given.get("skill")).split(":")[-1])
            elif writes(name, text, ui): return need
            else: need -= {s for s in need if f"{s}/SKILL.md" in text}
    return None


def builders(state, session, ui):
    """The sessions that built these screens, and what each had not loaded; None for one whose log is not here. A lane's own
    `check` puts its session on the local list, so no session id is ever written on the PR."""
    known = state.read_text("utf-8").split() if state.is_file() else []
    out = {}
    for s in dict.fromkeys([*known, session or os.environ.get("CLAUDE_CODE_SESSION_ID") or os.environ.get("CODEX_THREAD_ID") or ""]):
        if not (log := session_log(s)):
            if s and s in (*known, session): out[s] = None
        elif (late := loaded_late(log, ui)) is not None: out[s] = late
    if new := [s for s in out if out[s] is not None and s not in known]:
        state.parent.mkdir(parents=True, exist_ok=True)
        state.write_text("\n".join([*known, *new]), "utf-8")
    return out


def evidence(gh, repo, pr, body, files, state, session):
    """The "Frontend gate" section: needed when a `feat` or a new file changes what is drawn, checked wherever it is present."""
    drawn = [f for f in files if UI.search(f["filename"]) and f["changes"]]
    ui, text = [f["filename"] for f in drawn], section(body, "Frontend gate")
    if not ui or text is None and not re.match(r"\s*feat\b", pr["title"], re.I) and not any(f["status"] == "added" for f in drawn): return [], []
    if text is None: return [f"It changes {ui[0]} and has no \"Frontend gate\" section (feature, references/frontend-gate.md §3)."], []
    out, notes, seen = [], [], {}
    commits = [n["commit"]["oid"] for n in pr["commits"]["nodes"]]
    ran = [c for c in commits if any(c.startswith(s) for s in re.findall(r"(?<![\w/])[0-9a-f]{7,40}(?!\w)", text))]
    if not ran: out.append("Its Frontend gate names no commit of this PR as the one it ran on.")
    elif ran[-1] != pr["headRefOid"]:
        since = set(gh("api", f"repos/{repo}/compare/{ran[-1]}...{pr['headRefOid']}", "--jq", ".files[].filename").split("\n"))
        if stale := [f for f in ui if f in since]: out.append(f"Its Frontend gate ran on {ran[-1][:9]}, and {', '.join(stale[:5])} changed after that: run it again.")
    made = lambda sha: json.loads(gh("api", f"repos/{repo}/commits/{sha}", "--jq", "{at: .commit.committer.date, files: (.files | map({(.filename): .sha}) | add)}"))
    here = rf"https://(?:github\.com/{re.escape(repo)}/(?:blob|raw)|raw\.githubusercontent\.com/{re.escape(repo)})/([^/]+)/([^?#]+)"
    for link in sorted(set(re.findall(r"https?://[^\s)>\"'`\]]+", text))):
        try:
            if m := re.match(here, link, re.I):
                sha, name = m[1], unquote(m[2])
                if not re.fullmatch(r"[0-9a-f]{40}", sha): out.append(f"Pin this link to a commit, since a branch moves on: {link}"); continue
                if not re.search(r"\.(png|jpe?g|webp|gif)$", name, re.I): notes.append(f"not a picture, read it: {link}"); continue
                got = made(sha); blob = (got["files"] or {}).get(name)
                if not blob or ran and got["at"] < made(ran[-1])["at"]: out.append(f"{name} was not made for this version of the screens."); continue
                if blob in seen: out.append(f"{name} is the same file as {seen[blob]}."); continue
                if not PICTURE.match(base64.b64decode(gh("api", f"repos/{repo}/git/blobs/{blob}", "--jq", ".content"))): out.append(f"{name} is not a picture."); continue
                seen[blob] = name
            elif m := re.match(rf"https://github\.com/{re.escape(repo)}/actions/runs/(\d+)", link, re.I):
                sha, _, end = gh("api", f"repos/{repo}/actions/runs/{m[1]}", "--jq", '.head_sha+" "+(.conclusion//"unfinished")').strip().partition(" ")
                if end != "success" or sha not in (commits[commits.index(ran[-1]):] if ran else []): out.append(f"Run {m[1]} is {end} on {sha[:9]}: link a successful run of this version.")
            else: notes.append(f"not checked, open it: {link}")
        except RuntimeError as e:
            if not re.search(r"HTTP 4(04|22)", str(e)): raise
            out.append(f"Its evidence does not exist: {link}")
    if not seen: out.append("Its Frontend gate links no picture that shows this version of the screens.")  # a document or a green run shows no screen
    built = builders(state, session, ui)
    if not built or None in built.values(): out.append(f"No session log on this machine shows who built these screens{''.join(f' ({s})' for s in built if built[s] is None)}: the lane runs `merge-line.py check` itself, or pass --session <id>.")
    for s, late in built.items():
        if late: out.append(f"Session {s}, which built some of these screens, had not loaded {' and '.join(sorted(late))} first.")
    return out, notes


def check(gh, repo, pr, home, session=None):
    """(what refuses this handoff, what the person clearing it should read)."""
    got = json.loads(gh("api", f"repos/{repo}/pulls/{pr['number']}", "--jq", "{body, base: .base.sha}"))
    rows = gh("api", "--paginate", f"repos/{repo}/pulls/{pr['number']}/files?per_page=100", "--jq", ".[]")
    files = [json.loads(l) for l in rows.split("\n") if l.strip()]
    if len(files) != pr["changedFiles"]:
        files = from_git(got["base"], pr["headRefOid"])
        if files is not None and len(files) != pr["changedFiles"]: return [f"GitHub counts {pr['changedFiles']} changed files and Git here counts {len(files)}, so the list can't be trusted."], []
        if files is None: return [f"GitHub lists only part of its {pr['changedFiles']} files. Run this in a checkout that has both ends: git fetch origin {got['base']} {pr['headRefOid']}"], []
    state = home / "state" / "rig" / "builders" / f"{repo.split('/')[1]}#{pr['number']}"
    a, b = scope(pr, got["body"], files), evidence(gh, repo, pr, got["body"], files, state, session)
    return a[0] + b[0], a[1] + b[1]
