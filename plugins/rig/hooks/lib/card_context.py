"""The board cards a message names, with the rulings on them and on their parents, as text for the session. Run by card-context.sh.

The text goes to stdout alone; the state file keeps card ids and hashes, never card text.
"""
import hashlib, json, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

LIMIT = 8000  # Claude Code turns hook text over 10,000 characters into a file and a preview, Codex over 2,500 tokens
CARDS, HEAD = 3, 8  # cards added per message; lines of the first message, the brief, that can name the thread's own card
NOTES = 2000  # room the card's own text keeps when its rulings are long
DEADLINE = time.monotonic() + 9  # no lookup starts after this, so hooks.json's 15 s never drops what was read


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


def stamp(plan, chain):
    """Changes when a card in `chain` or any decision file does; no backlog call, so every message can ask."""
    rc = plan / "backlog.config.yml"
    named = re.search(r"^backlog_directory:\W*([\w./-]*\w)", rc.read_text("utf-8"), re.M) if rc.is_file() else None
    base = next((d for d in (plan / "backlog", plan / ".backlog") if (d / "config.yml").is_file()), plan / (named[1] if named else "backlog"))
    files = [*base.glob("decisions/*.md"), *(f for c in chain for f in base.glob(f"tasks/{c.lower()} - *.md"))]
    return digest(repr(sorted((f.name, f.stat().st_mtime_ns, f.stat().st_size) for f in files)))


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def field(name, text):
    m = re.search(rf"^{name}: (.+)$", text.split("\n## ")[0], re.M)
    return m[1] if m else ""


def read(plan, card):
    """The card, its parents' ids, the rulings that govern it and what could not be read; None when there is no card."""
    exe, env = shutil.which("backlog"), {**os.environ, "BACKLOG_CWD": str(plan), "NO_COLOR": "1"}

    def view(kind, ident):
        if time.monotonic() > DEADLINE: return ""
        try: return run(exe, kind, "view", ident, "--plain", env=env)
        except (OSError, subprocess.SubprocessError): return ""

    text = view("task", card)
    if not text: return None
    chain, problems, linked, at = [card], [], {}, text
    while True:
        for d in filter(None, field("Decisions", at).split(", ")): linked.setdefault(d, chain[-1])
        up = field("Parent", at).split(" ")[0].upper()
        if not up: break
        if up in chain:
            problems.append(f"The parent links loop back to {up}: fix them on the board.")
            break
        at = view("task", up)
        if not at:
            problems.append(f"MISSING: parent {up} could not be read, so its rulings are not here.")
            break
        chain.append(up)
    rulings, done, todo = [], set(), list(linked)
    with ThreadPoolExecutor(6) as pool:
        while todo:
            done.update(todo)
            after = []
            for d, out in zip(todo, pool.map(lambda d: view("decision", d), todo)):
                status, new = field("Status", out), field("Superseded by", out)
                if not out:
                    problems.append(f"MISSING: {d}, linked on {linked[d]}, could not be read.")
                elif status == "superseded":
                    if not new:
                        problems.append(f"{d} is superseded and names no replacement: not a ruling.")
                        continue
                    problems.append(f"{d} is replaced by {new}.")
                    linked.setdefault(new, linked[d])
                    if new not in done and new not in after: after.append(new)
                elif status == "rejected":
                    problems.append(f"{d} was rejected: not a ruling.")
                else:
                    body = re.split(r"\n## (?:Consequences|Alternatives)", out.partition("\n## Decision\n")[2])[0].strip()
                    where = "" if linked[d] == card else f" [from parent {linked[d]}]"
                    mark = "" if status == "accepted" else f" [{status}, not ruled]"
                    line = f"- {out.split(chr(10))[0]}{where}{mark}: " + (body or "no Decision text, read it").replace("\n", "\n  ")
                    rulings.append((d, line))
            todo = after
    rulings.sort(key=lambda r: int(re.sub(r"\D", "", r[0]) or 0), reverse=True)  # newest first: it is what gets cut last
    title = re.search(r"^# .+$", text, re.M)
    title = title[0] if title else f"# {card}"
    return {"chain": chain, "title": title, "problems": sorted(problems), "rulings": rulings,
            "rest": text.replace(title, "", 1).strip()}


def ruled(card):
    return "\n".join([*card["problems"], *(line for _, line in card["rulings"])])


def render(card, ident, room, shown, rest=None):
    """One card within `room` characters: title, gaps, rulings, then its own text, which is what gets cut."""
    rest = card["rest"] if rest is None else rest
    out = [card["title"], *card["problems"]]
    left = room - len("\n".join(out)) - min(len(rest), NOTES, room // 4)
    if card["rulings"]: out.append("Rulings that govern this card, newest first:")
    cut = []
    for d, line in card["rulings"]:
        if d in shown: out.append(f"- {d}: shown above.")
        elif len(line) <= left and not cut:
            out.append(line)
            shown.add(d)
            left -= len(line) + 1
        else: cut.append(d)
    if cut: out.append(f"NOT SHOWN, no room: {', '.join(cut)}. Read each before acting: `backlog decision view <id> --plain`.")
    text = "\n".join(out)
    space = max(0, room - len(text))
    if len(rest) > space:
        lost = [h for h in re.findall(r"^## (.+)$", rest, re.M) if f"## {h}" not in rest[:space]]
        rest = rest[:space] + f"\n[Cut here, {len(rest) - space} characters left{', with all of: ' + ', '.join(lost) if lost else ''}. The rest: `backlog task view {ident} --plain`.]"
    return f"{text}\n\n{rest}".strip()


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
    own, chain = seen["own"], seen.get("chain") or [seen["own"]]
    now = stamp(plan, chain) if own else None
    # The thread's own card is read again when its files moved, named or not; only changed rulings are then added.
    quiet = bool(own) and own not in named[:CARDS] and now != seen.get("stamp")
    wanted = named[:CARDS] + ([own] if quiet else [])
    with ThreadPoolExecutor(CARDS + 1) as pool:
        found = {c: card for c, card in zip(wanted, pool.map(lambda c: read(plan, c), wanted)) if card}
    fresh = {c: card for c, card in found.items() if c in named and seen["added"].get(c) != digest(ruled(card) + card["rest"])}
    if quiet and own in found and seen.get("rules") not in (None, digest(ruled(found[own]))):
        card = found[own]
        fresh = {own: {**card, "title": card["title"] + "\nThe rulings on your own card changed since they were last added.", "rest": ""}, **fresh}
    out, shown, room = [], set(), LIMIT // max(1, len(fresh))
    for c, card in fresh.items():
        if card["rest"]: seen["added"][c] = digest(ruled(card) + card["rest"])
        out.append(render(card, c, room, shown))
    if own in found:
        card = found[own]
        if card["chain"] != chain: now = stamp(plan, card["chain"])
        rules = digest(ruled(card))
        gap = any(p.startswith("MISSING") for p in card["problems"]) and rules != seen.get("rules")
        seen["chain"], seen["rules"], seen["stamp"] = card["chain"], rules, None if gap else now  # a new gap is retried once
    state.write_text(json.dumps(seen), "utf-8")
    if not out: return
    more = f" Also named, not added: {', '.join(named[CARDS:])}." if named[CARDS:] else ""
    head = f"From the project's board, read just now. The board folder is {plan}: run `backlog` there to read or change a card. Private: never post this text.{more}"
    sys.stdout.buffer.write("\n\n".join([head, *out, ""]).encode("utf-8"))


main()
