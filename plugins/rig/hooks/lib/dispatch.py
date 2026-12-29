"""What is wrong with a T3 launch, delegate or thread message, one line each; nothing when it may go. Run by dispatch.sh.

It reads the payload, the table in models.md, the board and rig's own state. It never asks the host or a model.
"""
import hashlib, json, os, re, sys
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python3 -I leaves the script's own folder out
import card_context as cards

TABLE = HERE.parent.parent / "skills" / "organizer" / "references" / "models.md"
FAMILY = r"opus|sonnet|haiku|fable|luna|sol|terra|astra|helium|gemini"
CODE, CHEAP, TOP = ("build", "fix", "design", "hard-bug"), ("lookup", "watch", "coordinate"), ("opus", "fable", "astra")
EFFORT = ["none", "minimal", "low", "medium", "high", "xhigh", "max", "ultra"]
ENDED = r"(completed|failed|cancelled|interrupted|rolled_back)\b"  # the host's words for a run that is over
ROLE = r"^\W*(?:you are (?:a|the|this) )?(lane|pr-watcher|organizer|judge)\b"
ROLE_TASK = {"pr-watcher": "watch", "organizer": "coordinate", "judge": "review"}


def said(brief, name):
    m = re.search(rf"\b{name}:[ \t]*(\S[^\n]*)", brief, re.I)
    return m[1].strip() if m else ""


def lines(brief):
    return [l for l in brief.splitlines() if l.strip() and not l.startswith("[T3 Code:")]


def role(brief):
    m = re.match(ROLE, (lines(brief) or [""])[0], re.I)
    return m[1].lower() if m else ""


def first_order(brief):
    """The brief's first word that is an instruction, past the role, the card and the labelled lines."""
    for l in lines(brief):
        l = re.sub(r"\btask:\s*\S+|\b(opus because|high because|fallback because|operator chose|organizer|watcher|takes over):([^.]|\.(?=\S))*\.?", "", l, flags=re.I)
        if re.match(ROLE, l, re.I): l = l.partition(".")[2]
        l = re.sub(r"^\W*((please|now|you|should|can|just)\b\W*)+", "", l, flags=re.I)
        if m := re.search(r"[A-Za-z]+", l): return m[0].lower()
    return ""


def table(level):
    """{task: {family: effort}} for this level, from the one table people read."""
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in TABLE.read_text("utf-8").splitlines() if l.startswith("|")]
    at = [c.strip("`") for c in rows[0]].index(level)
    return {r[0].strip("`"): {m[1].lower(): m[2] or "medium" for m in re.finditer(rf"\b({FAMILY})\b[ \d.]*(?:`(\w+)`)?", r[at], re.I)}
            for r in rows[2:] if r[0].startswith("`")}


def effort(options):
    """Providers send an options object or a list of {id, value}."""
    if isinstance(options, list): options = {o.get("id"): o.get("value") for o in options if isinstance(o, dict)}
    for k, v in (options or {}).items():
        if str(k).lower().replace("_", "") in ("effort", "reasoningeffort", "reasoning", "thoughtlevel"):
            return str(v.get("effort") if isinstance(v, dict) else v).lower()
    return ""


def model_faults(brief, pick, level):
    if level == "best": return []
    model, asked = str(pick.get("model") or ""), effort(pick.get("options"))
    if not model: return ["No model is named, so the thread would inherit yours. Name model and effort (organizer, references/models.md)."]
    m = re.search(rf"(?<![a-z])({FAMILY})(?![a-z])", model, re.I)
    family = m[1].lower() if m else model.lower()
    if family == "gemini" and model.lower().startswith("gemini-helium"): family = "helium"
    if family in said(brief, "Operator chose").lower(): return []
    rows, task = table(level), said(brief, "Task").split(" ")[0].strip("`.,;").lower() or ROLE_TASK.get(role(brief), "")
    if task not in rows: return [f"Add a line `Task: <kind>`, one of {', '.join(rows)} (organizer, references/models.md)."]
    fits, order, out = rows[task], first_order(brief), []
    if not fits or order in ("count", "tally"): return ["This is deterministic work: run the command yourself, no agent."]
    if role(brief) == "lane" and task not in CODE: out.append(f"A lane builds, and `Task: {task}` does not: use one of {', '.join(CODE)}.")
    if task not in CODE and order in ("implement", "build", "refactor", "fix", "migrate", "rewrite"):
        out.append(f"The brief says `Task: {task}` but starts with \"{order}\": declare the work it asks for.")
    names = " or ".join(f"{k} at {v}" for k, v in fits.items())
    if family not in fits:
        gone = said(brief, "Fallback because").lower()
        near = any(f in gone for f in fits) and not (task in CODE and family not in ("opus", "sonnet")) and not (task in CHEAP and family in TOP) and family != "fable"
        if not near: out.append(f"`{task}` goes to {names}, not {family}. If none of those can be reached, say `Fallback because: <which one> ...` and take the nearest tier.")
    if family == "opus" and not said(brief, "Opus because"): out.append("Opus without a stated reason: add `Opus because: <reason>`.")
    top = fits.get(family, "medium")
    if not asked and family != "haiku": out.append(f"No effort is named, so it would inherit yours. `{task}` runs at {top}.")
    elif asked and asked not in EFFORT: out.append(f"Effort {asked} is unknown.")
    elif asked and EFFORT.index(asked) > EFFORT.index(top) and (task in CHEAP or not said(brief, "High because")):
        out.append(f"`{task}` runs at {top}, not {asked}." + ("" if task in CHEAP else " Above that, add `High because: <reason>`."))
    return out + ([] if not out else ["What the operator picked themselves goes through with `Operator chose: <model>, <their words>`."])


def owners(card):
    """Who the board says holds the card: its assignees and the threads it links."""
    return [a.lstrip("@") for a in card.get("assignees") or []] + [cards.thread(r) or r for r in card.get("references") or [] if re.match(r"t3-thread:|mcp:|thread:", r)]


def card_in(brief, prefix):
    return re.search(rf"(?<![A-Za-z0-9]){prefix}-\d+(?:\.\d+)*", "\n".join(lines(brief)[:cards.HEAD]), re.I)


def destination(brief, cwd, root):
    """The repository a brief is for. The host's projectId doesn't say which that is, so `Project: <name>` does."""
    here, named = cards.project(cwd), said(brief, "Project")
    name = named.split()[0].strip("`.,;").removesuffix(".git").split("/")[-1] if named else here
    if name != here and not (root / name / "flow.json").is_file() and (own := cards.board(here, root)) and card_in(brief, own[1]): return here
    return name


def level_of(brief, cwd, root):
    """The model level of the project the work goes to, not of the one that sends it."""
    try: name = destination(brief, cwd, root)
    except Exception: name = ""  # the board check asks again and refuses
    for f in ([root / name / "flow.json"] if name else []) + [root / "models"]:
        try: level = json.loads(f.read_text("utf-8")).get("models") if f.suffix else f.read_text("utf-8").strip()
        except (OSError, ValueError): continue
        if level: return level if level in ("best", "saving") else "balanced"
    return "balanced"


def board_faults(tool, brief, inp, cwd, root):
    """A build lane of a project with a board: its card, that card's holds, and one launch per attempt."""
    task = said(brief, "Task").split(" ")[0].strip("`.,;").lower()
    lane = role(brief) == "lane"
    if not lane and (task not in CODE or tool == "delegate_task"): return []
    name = destination(brief, cwd, root)
    found = cards.board(name, root)
    if not found: return []
    plan, prefix = found
    m = card_in(brief, prefix)
    if not m:
        if inp.get("scratch"): return []  # a scratch thread has no repository to build in
        return [f"{name} has a board: name the lane's card ({prefix}-<n>) in the first lines, after finding or creating it.",
                *([] if said(brief, "Project") else ["A lane for another repository says `Project: <its name>`; projectId alone does not show which one it is."])]
    if tool == "create_threads": return ["Launch a card's lane alone with t3_thread_launch: one request id can't stand for several lanes."]
    ident, view = m[0].upper(), cards.loader(plan)
    card, out, chain = view("task", ident), [], []
    if not card: return [f"{ident} could not be read, so nothing says it may start."]
    at = card
    while at:
        chain.append(at["id"])
        who = ident if at is card else f"{ident}'s parent {at['id']}"
        for held in [x for x in [*(at.get("labels") or []), at["status"]] if re.search(cards.LABEL, x, re.I)]:
            out.append(f"{who} is held: {held}. Only lifting that on the board starts it.")
        ready = at.get("readiness") or {}
        # A parent often waits for its own children; that is no reason to keep them from starting.
        waits = [b for b in [*(ready.get("blockingDependencies") or []), *(ready.get("missingDependencies") or [])] if b not in chain and not (at is not card and b.startswith(at["id"] + "."))]
        if waits: out.append(f"{who} waits for {', '.join(waits)}.")
        up = at.get("parentTaskId")
        if up in chain: out.append(f"The parent links loop at {up}."); break
        at = view("task", up) if up else None
        if up and not at: out.append(f"{ident}'s parent {up} could not be read, so its holds are unknown.")
    if card.get("archived") or any(n.get("completed") for n in (card.get("dependencyGraph") or {}).get("nodes") or [] if n.get("id") == ident) or card["status"].lower() == "done":
        out.append(f"{ident} is finished: reopen it on the board first.")
    if tool == "delegate_task": return out
    if not cards.thread(said(brief, "Organizer")): out.append("Add `Organizer: <your thread id or link>`, so the lane's messages reach you once each.")
    if out: return out

    base = root / "state" / "rig" / "launches" / name
    key = lambda n: f"lane-{name}-{ident}-{n}"
    last = max([int(f.name.rpartition("#")[2]) for f in base.glob(f"{ident}#*")], default=0)
    given, over = str(inp.get("clientRequestId") or ""), said(brief, "Takes over")
    if last and given == key(last): return []  # the same launch again: the host answers with the thread it already made
    ended = lambda who: any(w and re.search(rf"(?<![\w-]){re.escape(w)}\W+{ENDED}", unquote(over), re.I) for w in who)
    if last and not ended([key(last)]):
        return [f"{ident} was already launched as {key(last)}. To retry or look it up, use that clientRequestId; an empty thread list proves nothing.",
                f"Only when that run is over: `Takes over: {key(last)} <completed|failed|cancelled|interrupted>` with clientRequestId {key(last + 1)}."]
    if not last and not card.get("isReady") and owners(card) and not ended(owners(card)):
        return [f"{ident} is {card['status']} with {', '.join(owners(card))}: write to that thread instead.",
                f"Only when it is over: `Takes over: <that thread or name> <completed|failed|cancelled|interrupted>` with clientRequestId {key(1)}."]
    if given != key(last + 1): return [f"Launch {ident} with clientRequestId {key(last + 1)}, and use the same one for every retry."]
    base.mkdir(parents=True, exist_ok=True)
    try: os.close(os.open(base / f"{ident}#{last + 1}", os.O_CREAT | os.O_EXCL))
    except FileExistsError: pass  # a launch at the same moment took this attempt with the same id, so the host makes one thread
    return []


def message_faults(inp, state):
    """A lane's or watcher's message to its organizer: what kind it is, and each matter once until someone answers."""
    organizer = state / "organizer"
    if not organizer.is_file() or organizer.read_text("utf-8") != cards.thread(str(inp.get("threadId") or "")): return []
    m = re.match(r"\W*((plan change|blocker|handoff)\b[^:\n]{0,80}):", str(inp.get("message") or ""), re.I)
    if not m:
        return ["Ask the operator directly. The organizer takes `Plan change:`, `Blocker:` or `Handoff:`. Name the matter before the colon.",
                "Progress goes on your card. A red check, a retry or a finding goes to the watcher, or stays yours with none."]
    mark = hashlib.sha256(" ".join(re.findall(r"\w+", m[1].lower())).encode()).hexdigest()[:12]
    key = f"ping-{state.name[:12]}-{mark}"
    try: os.close(os.open(state / mark, os.O_CREAT | os.O_EXCL))
    except FileExistsError:
        if inp.get("clientRequestId") != key:
            return [f"Suppressed: the organizer already has \"{m[1]}\" and has not answered. Put news about it on your card.",
                    f"If that message failed to send, repeat it with clientRequestId {key}. Another matter needs its own name before the colon."]
    return []


def main():
    try: call = json.loads(sys.stdin.buffer.read())
    except ValueError: return []  # no tool call to judge
    tool, inp, cwd = str(call.get("tool_name")).rpartition("__")[2], call.get("tool_input") or {}, call.get("cwd") or "."
    root = Path(os.environ.get("AI_CONTEXT_ROOT") or Path.home() / "ai-context")
    if tool == "t3_thread_send": return message_faults(inp, cards.pings(root, call["session_id"]))
    if tool == "create_threads": asked = [(str(t.get("prompt") or ""), t.get("target") or {}) for t in inp.get("threads") or []]
    elif tool == "delegate_task": asked = [(str(inp.get("task") or ""), inp.get("target") or {})]
    elif tool == "t3_thread_launch": asked = [(str(inp.get("message") or ""), inp.get("modelSelection") or {})]
    else: return []
    faults = [x for brief, pick in asked for x in model_faults(brief, pick, level_of(brief, cwd, root))]
    if faults: return faults  # before the board, so a refused launch reserves nothing
    try: return [x for brief, _ in asked for x in board_faults(tool, brief, inp, cwd, root)]
    except Exception as e: return [f"The board could not be checked ({type(e).__name__}: {e}), so this lane may not start."]


if __name__ == "__main__":
    sys.stdout.buffer.write("\n".join(dict.fromkeys(main())).encode("utf-8"))
