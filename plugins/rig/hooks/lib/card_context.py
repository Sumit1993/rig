"""The board cards a message names, with the decisions they link, as text for the session. Run by card-context.sh.

The text goes to stdout alone; the state file keeps card ids and hashes, never card text.
"""
import hashlib, json, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

LIMIT = 8000  # Claude Code turns hook text over 10,000 characters into a file and a preview, Codex over 2,500 tokens
CARDS, HEAD = 3, 8  # cards added per message; lines of the first message, the brief, that can name the thread's own card


def run(*args, **kw):
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", timeout=4, stdin=subprocess.DEVNULL,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), **kw)
    return r.stdout.strip() if r.returncode == 0 else ""


def board(cwd, root):
    """The board folder of the project in `cwd` and its card prefix, or None."""
    url = run("git", "-C", cwd, "remote", "get-url", "origin")
    flow = root / re.split(r"[/:]", url.removesuffix(".git"))[-1] / "flow.json"
    if not url or not flow.is_file(): return None
    plan = json.loads(flow.read_text("utf-8")).get("plan")
    if not plan: return None
    plan = Path(plan).expanduser()
    for f in ("backlog/config.yml", ".backlog/config.yml", "backlog.config.yml"):
        if (plan / f).is_file() and (m := re.search(r"^task_prefix:\W*([A-Za-z]+)", (plan / f).read_text("utf-8"), re.M)):
            return plan, m[1]
    return None


def read(plan, card):
    """The card and each decision it links, as backlog prints them; "" when there is none."""
    exe, env = shutil.which("backlog"), {**os.environ, "BACKLOG_CWD": str(plan), "NO_COLOR": "1"}
    view = lambda *a: run(exe, *a, "--plain", env=env)
    text = view("task", "view", card)
    linked = re.search(r"^Decisions: (.+)$", text.split("\n## ")[0], re.M)
    with ThreadPoolExecutor(4) as pool:
        return "\n\n".join([text, *pool.map(lambda d: "# " + view("decision", "view", d), linked[1].split(", ") if linked else [])]).strip()


def main():
    said = json.loads(sys.stdin.buffer.read())
    root = Path(os.environ.get("AI_CONTEXT_ROOT") or Path.home() / "ai-context")
    session = re.fullmatch(r"[\w-]{8,}", said["session_id"])[0]
    plan, prefix = board(said["cwd"], root)
    ids = lambda text: list(dict.fromkeys(m.upper() for m in re.findall(rf"(?<![A-Za-z0-9]){prefix}-\d+(?:\.\d+)*", text, re.I)))
    state = root / "state" / "rig" / "cards" / f"{session}.json"
    seen = json.loads(state.read_text("utf-8")) if state.is_file() else None
    if said["hook_event_name"] == "SessionStart":
        named = [seen["own"]] if seen and seen["own"] else []
        if said.get("source") == "compact" and seen: seen["added"] = {}  # what was added before is gone from the session
    else:
        named = ids(said["prompt"])
        if seen is None:
            seen = {"own": next(iter(ids("\n".join([l for l in said["prompt"].splitlines() if l.strip()][:HEAD]))), None), "added": {}}
            state.parent.mkdir(parents=True, exist_ok=True)
            for old in state.parent.glob("*.json"):
                if time.time() - old.stat().st_mtime > 30 * 86400: old.unlink(missing_ok=True)
    if seen is None: return
    with ThreadPoolExecutor(CARDS) as pool:
        found = list(zip(named, pool.map(lambda c: read(plan, c), named[:CARDS])))
    fresh = {c: text for c, text in found if text and seen["added"].get(c) != hashlib.sha256(text.encode()).hexdigest()}
    out, room = [], LIMIT // max(1, len(fresh))
    for c, text in fresh.items():
        seen["added"][c] = hashlib.sha256(text.encode()).hexdigest()
        if len(text) > room:
            text = text[:room] + f"\n[Cut here, {len(text) - room} characters left. The rest: `backlog task view {c} --plain`, and `backlog decision view <id> --plain`.]"
        out.append(text)
    state.write_text(json.dumps(seen), "utf-8")
    if not out: return
    more = f" Also named, not added: {', '.join(named[CARDS:])}." if named[CARDS:] else ""
    head = f"From the project's board, read just now. The board folder is {plan}: run `backlog` there to read or change a card. Private: never post this text.{more}"
    sys.stdout.buffer.write("\n\n".join([head, *out, ""]).encode("utf-8"))


main()
