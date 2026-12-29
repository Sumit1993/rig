"""Check explicit model selection and board eligibility before a T3 launch or delegation."""
import json, os, re, sys
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # python3 -I leaves the script's own folder out
import card_context as cards

CODE = ("build", "fix", "design", "hard-bug")
ENDED = r"(completed|failed|cancelled|interrupted|rolled_back)\b"  # the host's words for a run that is over
ROLE = r"^\W*(?:you are (?:a|the|this) )?(lane|pr-watcher|organizer|judge)\b"


def said(brief, name):
    m = re.search(rf"\b{name}:[ \t]*(\S[^\n]*)", brief, re.I)
    return m[1].strip() if m else ""


def lines(brief):
    return [l for l in brief.splitlines() if l.strip() and not l.startswith("[T3 Code:")]


def role(brief):
    m = re.match(ROLE, (lines(brief) or [""])[0], re.I)
    return m[1].lower() if m else ""


def effort(options):
    """Providers send an options object or a list of {id, value}."""
    if isinstance(options, list): options = {o.get("id"): o.get("value") for o in options if isinstance(o, dict)}
    for k, v in options.items() if isinstance(options, dict) else ():
        if str(k).lower().replace("_", "") in ("effort", "reasoningeffort", "reasoning", "thoughtlevel"):
            value = v.get("effort") if isinstance(v, dict) else v
            if isinstance(value, str) and value.strip(): return value
    return ""


def model_faults(pick):
    model = pick.get("model")
    if not isinstance(model, str) or not model.strip(): return ["No model is named. Choose a model and effort explicitly."]
    if not effort(pick.get("options")): return ["Name the effort for the selected model."]
    return []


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


def main():
    try: call = json.loads(sys.stdin.buffer.read())
    except ValueError: return []  # no tool call to judge
    tool, inp, cwd = str(call.get("tool_name")).rpartition("__")[2], call.get("tool_input") or {}, call.get("cwd") or "."
    root = Path(os.environ.get("AI_CONTEXT_ROOT") or Path.home() / "ai-context")
    if tool == "create_threads": asked = [(str(t.get("prompt") or ""), t.get("target") or {}) for t in inp.get("threads") or []]
    elif tool == "delegate_task": asked = [(str(inp.get("task") or ""), inp.get("target") or {})]
    elif tool == "t3_thread_launch": asked = [(str(inp.get("message") or ""), inp.get("modelSelection") or {})]
    else: return []
    faults = [x for _, pick in asked for x in model_faults(pick)]
    if faults: return faults  # before the board, so a refused launch reserves nothing
    try: return [x for brief, _ in asked for x in board_faults(tool, brief, inp, cwd, root)]
    except Exception as e: return [f"The board could not be checked ({type(e).__name__}: {e}), so this lane may not start."]


if __name__ == "__main__":
    sys.stdout.buffer.write("\n".join(dict.fromkeys(main())).encode("utf-8"))
