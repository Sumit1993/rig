"""A short assignment for each board card a message names, built from `backlog --json`. Run by card-context.sh.

The text goes to stdout alone; the state file keeps card ids and hashes, never card text.
"""
import hashlib, json, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import unquote

LIMIT, MAIN, OTHER, OTHERS, HEAD = 5000, 3200, 700, 2, 8  # characters; other cards added; brief lines naming the own card
DEADLINE = time.monotonic() + 9  # no lookup starts after this, so hooks.json's 15 s never drops what was read
HOLD = r"\b(on hold|parked|paused|is held|waiting for the operator|no release)\b"
LIFT = r"\b(resumed|unparked|lifted)\b|(\b(not|never|no longer)|n't)\W+(\w+\W+){0,2}(on hold|parked|paused|held|waiting)\b"
LABEL = r"^(on[ -]?)?(paused|hold|held|parked|blocked|withdrawn)$"
MUST = r"^(do not|never|no |park|hold|pause)|\b(no release|do not|must not|never|only|until)\b"
QUIET = ("status", "blocked", "gap", "hold", "rule", "decision", "questions")  # own card changes that arrive unasked


def run(*args, **kw):
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", timeout=4, stdin=subprocess.DEVNULL,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), **kw)
    return r.stdout.strip() if r.returncode == 0 else ""


def project(cwd):
    """The name of the repository in `cwd`, "" when there is none."""
    return re.split(r"[/:]", run("git", "-C", cwd, "remote", "get-url", "origin").removesuffix(".git"))[-1]


def board(name, root):
    """The board folder of the project `name` and its card prefix; None without one, an error when it can't be read."""
    flow = root / name / "flow.json"
    if not name or not flow.is_file(): return None
    plan = json.loads(flow.read_text("utf-8")).get("plan")
    if not plan: return None
    plan = Path(plan).expanduser()
    for f in ("backlog/config.yml", ".backlog/config.yml", "backlog.config.yml"):
        if (plan / f).is_file() and (m := re.search(r"^task_prefix:\W*([A-Za-z]+)", (plan / f).read_text("utf-8"), re.M)):
            return plan, m[1]
    raise FileNotFoundError(f"no board in {plan}")


def assigned(text, card):
    """The card a message hands this thread: a brief's, a work order's or a bare id. A mention in passing is none."""
    head = [l.strip(" #>*-`") for l in text.splitlines() if l.strip()][:HEAD]
    brief = any(re.match(r"(lane|pr-watcher)\s*([.:,\u2014\u2013-]|$)|you are (a|the|this) (lane|pr-watcher)\b", l, re.I) for l in head)
    order = r"(?:^|[.!:;\u2014\u2013]\s+)(?:your (?:card|assignment)(?: is)?|card|assignment|assigned|work on|pick up|take|fix|build|implement|design|finish|resume|continue)[\s:\u2014-]*(?:card\s+|on\s+)?"
    for line in head:
        found = re.search(rf"{card}", line, re.I) if brief else (
            re.search(rf"{order}({card})", line, re.I) or re.match(rf"({card})(\s+[\u2014\u2013-]\s|(?:[\s,+&]+{card})*$)", line, re.I))
        if found: return found[0 if brief else 1].upper()


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def stamp(plan, cards):
    """Changes when one of `cards` or any decision file does; no backlog call, so every message can ask."""
    rc = plan / "backlog.config.yml"
    named = re.search(r"^backlog_directory:\W*([\w./-]*\w)", rc.read_text("utf-8"), re.M) if rc.is_file() else None
    base = next((d for d in (plan / "backlog", plan / ".backlog") if (d / "config.yml").is_file()), plan / (named[1] if named else "backlog"))
    files = [*base.glob("decisions/*.md"), *(f for c in cards for f in base.glob(f"tasks/{c.lower()} - *.md"))]
    return digest(repr(sorted((f.name, f.stat().st_mtime_ns, f.stat().st_size) for f in files)))


def short(text, n):
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)|\*\*|<!--.*?-->", "", text or "")
    text = " ".join(re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text).split())
    return text if len(text) <= n else text[:n - 1].rstrip() + "…"


def sentences(*texts):
    return [s.strip() for t in texts for line in (t or "").splitlines() for s in re.split(r"(?<=[.!?])\s+", line) if s.strip()]


def body(decision):
    """The decision's own sentences, without headings and section markers."""
    text = re.sub(r"<!--.*?-->|^#+ .*$", "", decision["content"], flags=re.M)
    return sentences(text)


def hold(card):
    """The one sentence of the card's prose that still speaks of a hold; notes are appended, so later wins."""
    said = sentences(card.get("description"), card.get("implementationNotes"))
    since = max([i for i, s in enumerate(said) if re.search(LIFT, s, re.I)], default=-1) + 1
    found = [s for s in said[since:] if re.search(HOLD, s, re.I)]
    return ([s for s in found if re.search(r"\boperator\b", s, re.I)] or found or [None])[-1]


def plain(text):
    return " ".join(re.findall(r"\w+", text.lower()))


def thread(text):
    """The bare T3 thread id in an id, a t3-thread:// link or a line that holds one; "" when there is none."""
    m = re.search(r"t3-thread://[^/\s]+/[^/\s]+/([\w%:-]{8,})", text) or re.search(r"(?<![\w%:/-])(?!t3-thread)((?=mcp:|thread:|[\w%:-]*\d)[\w%:-]{8,})", text)
    return unquote(m[1]).rstrip(":") if m else ""


def pings(root, session):
    """The folder of what this session told its organizer: who that is, and a mark per matter."""
    return root / "state" / "rig" / "pings" / re.fullmatch(r"[\w-]{8,}", session)[0]


def note_organizer(prompt, state):
    """Keep who briefed this lane or watcher, and forget what was told once they or a person write again."""
    sender = re.match(r'\[T3 Code: the agent in T3 thread "([^"]+)"', prompt)
    sender = thread(sender[1]) if sender else ""
    brief = re.sub(r"^\[T3 Code:[^\]]*\]\s*", "", prompt)
    line = re.search(r"\borganizer:([^\n]+)", brief, re.I)
    named = line and thread(line[1]) or sender
    known = state / "organizer"
    if not known.is_file():
        if not (named and re.match(r"\W*(lane|pr-watcher)\b", brief, re.I)): return
        state.mkdir(parents=True, exist_ok=True)
        known.write_text(named, "utf-8")
    elif sender and sender == known.read_text("utf-8") or not re.match(r"\[T3 Code:|<|\[SYSTEM|Update on pull request", prompt):
        for mark in state.iterdir():
            if mark != known: mark.unlink(missing_ok=True)


def trim(state):
    """An idle session's state, down to its assignment: a thread may wake after months, and the rest is read again."""
    try: kept = {k: v for k, v in json.loads(state.read_text("utf-8")).items() if k in ("own", "pending") and v}
    except (OSError, ValueError, AttributeError): kept = {}
    if kept: state.write_text(json.dumps({"own": None, "added": {}, **kept}), "utf-8")
    else: state.unlink(missing_ok=True)


def loader(plan):
    exe, env = shutil.which("backlog") or "backlog", {**os.environ, "BACKLOG_CWD": str(plan), "NO_COLOR": "1"}

    def view(kind, ident):
        if time.monotonic() > DEADLINE: return None
        try: return json.loads(run(exe, kind, "view", ident, "--json", env=env))[kind]
        except (OSError, ValueError, KeyError, subprocess.SubprocessError): return None

    return view


def read(view, ident):
    """The card, its parents and the decisions that govern them; None when there is no card."""
    card = view("task", ident)
    if not card: return None
    chain, gaps, at = [card], [], card
    while up := at.get("parentTaskId"):
        if up in [c["id"] for c in chain]:
            gaps.append(f"The parent links loop back to {up}: fix them on the board.")
            break
        at = view("task", up)
        if not at:
            gaps.append(f"MISSING: parent {up} could not be read, so its rulings are not here.")
            break
        chain.append(at)
    linked = {}
    for c in chain:
        replaced = {n["decisionId"]: n for n in c.get("decisionNotices") or []}
        for d in c.get("decisions") or []:
            n = replaced.get(d)
            if not n:
                linked.setdefault(d, c["id"])
            elif new := n.get("activeSuccessorId"):
                gaps.append(f"{d} is replaced by {new}.")
                linked.setdefault(new, c["id"])
            elif n.get("status") == "missing":
                gaps.append(f"MISSING: {d}, linked on {c['id']}, could not be read.")
            else:
                gaps.append(f"{d} is {n.get('status')}: not a ruling.")
    with ThreadPoolExecutor(6) as pool:
        found = list(zip(linked, pool.map(lambda d: view("decision", d), linked)))
    decisions = []
    for d, got in found:
        if not got: gaps.append(f"MISSING: {d}, linked on {linked[d]}, could not be read.")
        elif got["status"] in ("rejected", "superseded"): gaps.append(f"{d} is {got['status']}: not a ruling.")
        else: decisions.append((got, linked[d]))
    decisions.sort(key=lambda x: int(re.sub(r"\D", "", x[0]["id"]) or 0), reverse=True)
    return {"chain": chain, "gaps": sorted(set(gaps)), "decisions": decisions,
            "watch": [c["id"] for c in chain] + [d for c in chain for d in c.get("dependencies") or []]}


def items(got, brief=False):
    """The assignment as (key, priority, line, what a change of it is judged by), in reading order."""
    card, out = got["chain"][0], []
    ident = card["id"]

    def add(key, priority, line, basis=None):
        out.append((key, priority, line, basis or line))

    parent = f", child of {card['parentTaskId']}" if card.get("parentTaskId") else ""
    add("status", 0, f"Status: {card['status']}{parent}")
    for c in got["chain"]:
        ready, who = c.get("readiness") or {}, "" if c is card else f"parent {c['id']} "
        blocking = ready.get("blockingDependencies") or []
        missing = ready.get("missingDependencies") or []
        if blocking or missing:
            add(f"blocked {c['id']}", 0, f"BLOCKED: {who}waits for {', '.join(blocking + missing)}{' (missing from the board)' if missing else ''}")
    for n, gap in enumerate(got["gaps"]):
        add(f"gap {digest(gap)}", 1, gap)
    add("objective", 4, f"Objective: {short(card.get('description'), 160 if brief else 320)}")
    for c in got["chain"]:
        for label in [x for x in c.get("labels") or [] if re.search(LABEL, x, re.I)]:
            add(f"hold {c['id']} label {label}", 0, f"HELD: {c['id']} is labelled {label}.")
    held = [(c["id"], h) for c in got["chain"] if (h := hold(c))]
    held = [(i, h) for i, h in held if not any(plain(h) != plain(o) and plain(h) in plain(o) for _, o in held)]
    for owner, h in held[:1 if brief else 3]:
        add(f"hold {owner}", 2, f"{owner} text mentions a hold, check it still applies: {short(h, 170)}", h)
    open_ac = [a for a in card.get("acceptanceCriteria") or [] if not a.get("checked")]
    if brief:
        for d, _ in got["decisions"]:
            add(f"decision {d['id']}", 6, "", [d["status"], *body(d)])  # said only once it changes
        add("criteria", 3, f"Criteria open: {len(open_ac)}" if card.get("acceptanceCriteria") else "No acceptance criteria on the card.")
        if got["decisions"]: add("decisions", 3, f"Decisions to read on it: {short(', '.join(d['id'] for d, _ in got['decisions']), 200)}.")
    else:
        if not card.get("acceptanceCriteria"): add("criteria", 5, "No acceptance criteria on the card.")
        for a in open_ac[:5]:
            add(f"criterion #{a.get('index')}", 5, f"Open criterion #{a.get('index')}: {short(a.get('text'), 180)}")
        if len(open_ac) > 5: add("criteria", 5, f"{len(open_ac) - 5} more open criteria.")
    asked = [q for c in got["chain"] for q in [(c["id"], q.get("index")) for q in c.get("questions") or [] if not q.get("answer")]]
    if asked:
        add("questions", 2, f"Open questions: {len(asked)} ({', '.join(f'{c} Q{i}' for c, i in asked[:8])}).")
    if not brief:
        musts = [(d["id"], s) for d, _ in got["decisions"]
                 for s in sentences(d["content"].partition("## Decision")[2].split("\n## ")[0]) if re.search(MUST, s, re.I)]
        for d, s in musts[:5]:
            add(f"rule {d} {digest(s)}", 3, f"Restriction, {d}: {short(s, 170)}")
        if got["decisions"]:
            add("decisions", 2, "Decisions that govern this card, newest first. A title is only a pointer; read the text before relying on one:")
        for d, owner in got["decisions"]:
            mark = "" if d["status"] == "accepted" else f" [{d['status']}, not ruled]"
            add(f"decision {d['id']}", 6, f"- {d['id']}{'' if owner == ident else f' (from {owner})'}{mark}: {short(d['title'], 60)}",
                [d["status"], *body(d)])
    steps = [s for s in sentences(card.get("description"), card.get("implementationNotes")) if re.search(r"\bnext\b[^:]{0,30}:", s, re.I)]
    if steps: add("next", 4, f"Next, as last written: {short(re.sub(r'^.*?\bnext\b[^:]{0,30}:\s*', '', steps[-1], flags=re.I), 220)}")
    proof = [r for r in (card.get("references") or []) + (card.get("documentation") or []) if not r.startswith("mcp:")]
    if proof and not brief:
        add("evidence", 7, f"Evidence and documents: {short(', '.join(proof[:5]), 320)}{f' and {len(proof) - 5} more' if len(proof) > 5 else ''}")
    return out


def changes(entry, old, got):
    """The line for a decision that is new to the session or reads differently: what is new in it, and where to read."""
    key, _, _, (status, *said) = entry
    d = next(d for d, _ in got["decisions"] if key == f"decision {d['id']}")
    ruling = sentences(d["content"].partition("## Decision")[2].split("\n## ")[0])
    new = [x for x in said if old and digest(x) not in old[1:]]
    new.sort(key=lambda x: x not in ruling)
    what = [f"{'CHANGED' if old else 'NEW'} {d['id']} ({short(d['title'], 60)})."]
    if old and old[0] != digest(status): what.append(f"Now {status}.")
    if new or not old: what.append(f"{'New or reworded' if old else 'It begins'}: \u201c{short(' '.join(new or ruling[:2]), 240)}\u201d")
    if old and (gone := len(set(old[1:]) - {digest(x) for x in said})): what.append(f"{gone} earlier sentence(s) no longer there.")
    what.append(f"Read it: `backlog decision view {d['id']} --plain`.")
    return key, 1, " ".join(what), entry[3]


def render(title, entries, ident, room, note="", told=None):
    """Entries by priority until `room` is full, printed in reading order; what was left out is said."""
    more = f"Full card, history and answers: `backlog task view {ident} --plain`."
    left, keep = room - len(title) - len(note) - len(more) - 100, set()
    told = set() if told is None else told
    for i, (key, _, line, basis) in enumerate(entries):  # a hold or restriction is printed once per message
        if key.startswith(("hold ", "rule ")):
            said = plain(basis if key.startswith("hold ") and "label" not in key else line)
            if any(said in o for o in told): entries[i] = (key, 9, "", basis)
            told.add(said)
    for i, (_, _, line, _) in sorted(enumerate(entries), key=lambda e: e[1][1]):
        if len(line) + 1 <= left:
            keep.add(i)
            left -= len(line) + 1
    lost = [e[0] for i, e in enumerate(entries) if i not in keep and e[2]]
    said = sorted({k.split()[1] if k.startswith("decision ") else k.split()[0] for k in lost})
    out = [title, note, *(e[2] for i, e in enumerate(entries) if i in keep)]
    if lost: out.append(f"Left out for size: {short(', '.join(said), 140)}.")
    return "\n".join(filter(None, [*out, more]))


def main():
    said = json.loads(sys.stdin.buffer.read())
    root = Path(os.environ.get("AI_CONTEXT_ROOT") or Path.home() / "ai-context")
    session = re.fullmatch(r"[\w-]{8,}", said["session_id"])[0]
    if said["hook_event_name"] == "UserPromptSubmit": note_organizer(said["prompt"], pings(root, session))
    plan, prefix = board(project(said["cwd"]), root)
    card_id = rf"(?<![A-Za-z0-9]){prefix}-\d+(?:\.\d+)*"
    ids = lambda text: list(dict.fromkeys(m.upper() for m in re.findall(card_id, text, re.I)))
    state = root / "state" / "rig" / "cards" / f"{session}.json"
    seen = json.loads(state.read_text("utf-8")) if state.is_file() else None
    claim = None
    if said["hook_event_name"] == "SessionStart":
        named = []
        if said.get("source") == "compact" and seen:
            seen["added"], seen["lost"] = {}, None  # what was added before is gone from the session
    else:
        named = ids(said["prompt"])
        if seen is None:
            seen = {"own": None, "added": {}}
            state.parent.mkdir(parents=True, exist_ok=True)
            for old in state.parent.glob("*.json"):
                if time.time() - old.stat().st_mtime > 30 * 86400: trim(old)
        if not seen["own"]: claim = assigned(said["prompt"], card_id)
    if seen is None: return
    own = seen["own"]
    # An assignment not read yet is asked for on every message, until it reads or a later one takes its place.
    claim = None if own else claim or seen.get("pending")
    if said["hook_event_name"] == "SessionStart": named = [c for c in [own or claim] if c]
    watch = seen.get("watch") or [own]
    now = stamp(plan, watch) if own else None
    # The main card is the thread's own or its assignment when named, else the first named; the others get a few lines.
    main_card = claim or (own if own in named else next(iter(named), None))
    wanted = ([main_card] + [c for c in named if c != main_card][:OTHERS]) if main_card else []
    lost = bool(own) and seen.get("lost") == own
    quiet = bool(own) and own not in wanted and (lost or now != seen.get("stamp"))
    view = loader(plan)
    with ThreadPoolExecutor(4) as pool:
        asked = wanted + ([own] if quiet else [])
        found = {c: got for c, got in zip(asked, pool.map(lambda c: read(view, c), asked)) if got}
    out, told, mine = [], set(), own or claim
    if claim in found: own, seen["own"] = claim, claim
    seen["pending"] = None if own else claim
    gone_dark = mine if mine in asked and mine not in found else None
    if gone_dark and seen.get("lost") != gone_dark:
        out.append(f"# {gone_dark} - UNREADABLE\nThis thread's card could not be read: it is not on the board, or the lookup failed. "
                   f"Treat its status and rulings as unknown; try `backlog task view {gone_dark} --plain`. It is added again once readable.")
        seen["lost"] = gone_dark
    if mine in found and seen.get("lost") == mine:
        seen["lost"] = None
        seen["added"].pop(mine, None)  # readable again: whole, not as a change
    brief_before = set(seen.get("brief") or [])
    for c in ([own] if quiet else []) + wanted:
        if c not in found: continue
        brief = c != main_card and c != own
        if not brief and c in brief_before: seen["added"].pop(c, None)  # promoted: its parents' rulings come whole
        entries = items(found[c], brief)
        hashes = {key: [digest(x) for x in basis] if isinstance(basis, list) else digest(basis) for key, _, _, basis in entries}
        before = seen["added"].get(c)
        before = before if isinstance(before, dict) else {}
        unasked = quiet and c == own and bool(before)
        changed = [e for e in entries if before.get(e[0]) != hashes[e[0]] and (not unasked or e[0].startswith(QUIET))]
        gone = [k for k in before if k not in hashes and (not unasked or k.startswith(QUIET))]
        if brief and c not in brief_before: gone = []  # fewer lines for a card now on the side is not a change to it
        if before:  # a restriction of a decision that reads as before is not news, whatever pushed it into view
            changed = [e for e in changed if not (e[0].startswith("rule ") and before.get(f"decision {e[0].split()[1]}") == hashes.get(f"decision {e[0].split()[1]}"))]
            changed = [changes(e, before.get(e[0]), found[c]) if e[0].startswith("decision ") and isinstance(e[3], list) else e for e in changed]
        title = f"# {c} - {short(found[c]['chain'][0]['title'], 120)}"
        if changed or gone:
            note = ""
            if before:
                note = "Only what changed since it was last added."
                names = {"decision": "{1}", "criterion": "criterion {1}", "blocked": "the block on {1}", "hold": "the hold on {1}", "questions": "open questions"}
                dropped = [names[w[0]].format(*w) for w in (k.split() for k in gone) if w[0] in names]
                if dropped: note += f" No longer there: {short(', '.join(dropped), 200)}."
            out.append(render(title, changed, c, OTHER if brief else MAIN, note, told))
        brief_before = brief_before | {c} if brief else brief_before - {c}
        if unasked: hashes = {**before, **{k: v for k, v in hashes.items() if k.startswith(QUIET)}}
        if unasked: hashes = {k: v for k, v in hashes.items() if k not in gone}
        seen["added"][c] = hashes
    if own in found:
        got = found[own]
        if got["watch"] != watch: now = stamp(plan, got["watch"])
        gaps = digest("".join(got["gaps"]))
        retry = any(g.startswith("MISSING") for g in got["gaps"]) and gaps != seen.get("gaps")
        seen["watch"], seen["gaps"], seen["stamp"] = got["watch"], gaps, None if retry else now  # a new gap is retried once
    seen["brief"] = sorted(brief_before)
    state.write_text(json.dumps(seen), "utf-8")
    if not out: return
    rest = [c for c in named if c not in wanted]
    also = f" Also named, not added: {', '.join(rest[:12])}." if rest else ""
    head = f"Assignment from the project's board ({plan}), read just now: a summary, not authorization. Private: never post this text.{also}"
    sys.stdout.buffer.write("\n\n".join([head, *out, ""])[:LIMIT].encode("utf-8"))


if __name__ == "__main__": main()
