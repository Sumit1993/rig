#!/usr/bin/env python3
"""The merge line: the parts of landing a pull request that neither GitHub nor the harness does.

  merge-line.py clear <pr> <full sha> [--review-again]   record that this content may merge
  merge-line.py check <pr>                               whether the PR's own account of itself holds; `clear` asks this too
  merge-line.py why <pr>                                 what still holds it, or "ready"
  merge-line.py load                                     how full the line is, and whether to land before starting more
  merge-line.py add <pr> [--first] | drop <pr> | list    the review queue
  merge-line.py report [--json] [--lanes FILE] [--installed SHA]           inspect board, delivery evidence and dependencies without writes
  merge-line.py tick [--dry-run]                         merge one PR that is ready, ask for the next review, move the board's cards

All take --repo owner/name (default: the checkout's origin). `tick` is for a scheduler, every 2 minutes; no model runs.
A clearance is the commit status `rig/cleared`, holding a hash of the PR's own diff. Merging the base in leaves that
diff alone, so the clearance holds; any other change needs a new one. GitHub's auto-merge stays on after a push, so
`tick` turns it off wherever it finds it and merges itself, at the exact commit it checked.
"""
import argparse, datetime as dt, hashlib, json, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import handoff

CONTEXT, HOLD = "rig/cleared", {"needs-operator", "blocked", "parked"}
BOT, ASK, SKIP = "coderabbitai", "@coderabbitai review", "coderabbit_skip"
GAP, UNANSWERED = dt.timedelta(minutes=10), dt.timedelta(hours=1)  # a request nobody answered is asked once more
HOME = Path(os.environ.get("AI_CONTEXT_ROOT") or Path.home() / "ai-context")
STATE = HOME / "state" / "rig" / "review-queue.json"

CLEARED = 'status{context(name:"rig/cleared"){state description createdAt creator{login}}}'
CHECKS = "statusCheckRollup{contexts(first:100){nodes{...on CheckRun{name conclusion startedAt checkSuite{conclusion}} ...on StatusContext{context state description createdAt}}}}"
LIGHT = """number title state isDraft headRefOid headRefName baseRefName changedFiles author{__typename login}
 autoMergeRequest{enabledAt} labels(first:30){nodes{name}} """
FIELDS = LIGHT + """createdAt readyEvents:timelineItems(last:1,itemTypes:[READY_FOR_REVIEW_EVENT]){nodes{...on ReadyForReviewEvent{createdAt}}}
 mergeStateStatus stackEntry{stack{baseRefName}} reviews(last:50){nodes{author{login} submittedAt body commit{oid}}}
 reviewThreads(first:100){nodes{isResolved}} comments(last:60){nodes{author{login} createdAt updatedAt body}}
 checks:commits(last:1){nodes{commit{%s}}} commits(last:50){nodes{commit{oid %s}}}
 timelineItems(last:20,itemTypes:[HEAD_REF_FORCE_PUSHED_EVENT]){nodes{...on HeadRefForcePushedEvent{beforeCommit{oid %s}}}}
""" % (CHECKS, CLEARED, CLEARED)


class Refused(Exception):
    pass


def gh(*args, stdin=None, timeout=60):
    r = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", timeout=timeout, input=stdin,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if r.returncode:
        raise RuntimeError(f"gh {' '.join(args[:3])}: {r.stderr.strip()[:300]}")
    return r.stdout


def now(): return dt.datetime.now(dt.timezone.utc)
def ts(s): return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
def say(m): print(f"{now():%Y-%m-%dT%H:%MZ} {m}", flush=True)
def nodes(x): return [n for n in (x or {}).get("nodes") or [] if n]
def login(x): return ((x or {}).get("author") or {}).get("login") or ""


def settings(repo):
    """flow.json of the project. Missing is an unmanaged project ({}); unreadable is an error, never a default."""
    f = HOME / repo.split("/")[1] / "flow.json"
    try: s = json.loads(f.read_text("utf-8"))
    except FileNotFoundError: return {}
    except (OSError, ValueError) as e: raise Refused(f"cannot read {f}: {e}")
    if not isinstance(s, dict): raise Refused(f"{f} is not a JSON object")
    return s


def me(): return gh("api", "user", "--jq", ".login").strip()


def query(repo, what, **ints):
    o, r = repo.split("/")
    q = "query($o:String!,$r:String!%s){repository(owner:$o,name:$r){%s}}" % ("".join(f",${k}:Int!" for k in ints), what)
    args = ["api", "graphql", "-f", "query=" + q, "-f", "o=" + o, "-f", "r=" + r]
    for k, v in ints.items(): args += ["-F", f"{k}={v}"]
    for left in (2, 1, 0):  # an answer takes seconds, so a read that stalls is dropped early and asked again
        try: return json.loads(gh(*args, timeout=30))["data"]["repository"]
        except (RuntimeError, subprocess.TimeoutExpired) as e:
            stalled = isinstance(e, subprocess.TimeoutExpired)
            if not stalled and not re.search(r"HTTP 5\d\d", str(e)): raise
            if not left: raise RuntimeError(f"GitHub gave no answer in three tries: {'30 seconds each' if stalled else e}")


def one(repo, n):
    pr = query(repo, "pullRequest(number:$n){%s}" % FIELDS, n=n)["pullRequest"]
    if not pr: raise Refused(f"#{n} not found in {repo}")
    return pr


def every(repo):
    """All open PRs. Only one that could merge or be reviewed is read in full; a draft, release or bot PR has empty details."""
    out, after = [], "null"
    while True:
        page = query(repo, "pullRequests(states:OPEN,first:50,after:%s){pageInfo{hasNextPage endCursor} nodes{%s}}" % (after, LIGHT))["pullRequests"]
        out += nodes(page)
        if not page["pageInfo"]["hasNextPage"]: break
        after = json.dumps(page["pageInfo"]["endCursor"])
    empty = dict.fromkeys(("reviews", "reviewThreads", "comments", "checks", "commits", "timelineItems"), {})
    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(lambda p: {**empty, **p} if p["isDraft"] or automatic(p) else one(repo, p["number"]), out))


# --- clearance follows content ---

def fingerprint(diff):
    """Hash of a unified diff without line numbers, so a hunk the base only moved reads the same. The routine named
    in a hunk's header counts, so an edit moved between two look-alike routines does not. So does whitespace."""
    out, index = [], ""
    for line in diff.split("\n"):
        if line.startswith("index "): index = line; continue
        if line.startswith("@@"): line = "@@" + line.split("@@", 2)[-1]
        elif line.startswith("Binary files "): line += index
        out.append(line)
    return hashlib.sha256("\n".join(out).encode("utf-8", "surrogatepass")).hexdigest()[:40]


def diff_of(repo, pr, sha=None):
    """The PR's own change against its base, or None when GitHub can't give the whole diff."""
    if pr["changedFiles"] >= 300: return None  # GitHub cuts the diff there
    try: diff = gh("api", "-H", "Accept: application/vnd.github.diff", f"repos/{repo}/compare/{quote(pr['baseRefName'], safe='')}...{sha or pr['headRefOid']}")
    except (RuntimeError, subprocess.TimeoutExpired): return None
    return diff if diff.strip() else None


def moved_only(old, new):
    """Whether every file the base left alone is byte for byte what was cleared. The fingerprint can't see an edit
    moved between two identical blocks of one routine; the file's own hash can."""
    def blobs(diff):
        out, name = {}, ""
        for line in diff.split("\n"):
            if line.startswith("diff --git "): name = line
            elif line.startswith("index "): out[name] = [h[:7] for h in line.split()[1].split("..")]
        return out
    a, b = blobs(old), blobs(new)
    return all(a[n][0] != b[n][0] or a[n][1] == b[n][1] for n in a.keys() & b.keys())


def clearance(pr, who):
    """The newest clearance `who` gave this PR, also from before a force-push: {sha, hash, at, again}, or None.
    The number is in the text because one commit can be the head of two PRs."""
    commits = [n["commit"] for n in nodes(pr["commits"])] + [n.get("beforeCommit") for n in nodes(pr["timelineItems"])]
    found = []
    for c in commits:
        x = ((c or {}).get("status") or {}).get("context") or {}
        m = re.match(rf"#{pr['number']} content ([0-9a-f]{{40}}|unhashed)", x.get("description") or "")
        if x.get("state") == "SUCCESS" and m and (x.get("creator") or {}).get("login") == who:
            found.append({"at": x["createdAt"], "sha": c["oid"], "hash": m[1], "again": "review again" in x["description"]})
    return max(found, key=lambda f: f["at"], default=None)


def still_cleared(repo, pr, c):
    """True or False; None when the diff could not be read just now."""
    if c["hash"] == "unhashed": return c["sha"] == pr["headRefOid"]
    diff = diff_of(repo, pr)
    if diff is None: return None if pr["changedFiles"] < 300 else False
    if fingerprint(diff) != c["hash"]: return False
    if c["sha"] == pr["headRefOid"]: return True
    old = diff_of(repo, pr, c["sha"])
    return None if old is None else moved_only(old, diff)


def mark(repo, sha, state, text):
    gh("api", f"repos/{repo}/statuses/{sha}", "-f", "state=" + state, "-f", "context=" + CONTEXT, "-f", "description=" + text)


def automatic(pr):
    """Release and bot PRs: the operator's or a workflow's, never this script's."""
    return pr["headRefName"].startswith("release-please--") or (pr.get("author") or {}).get("__typename") == "Bot"


def labels(pr): return {l["name"] for l in nodes(pr["labels"])}


def reviews(pr, since=None):
    """CodeRabbit's reviews as (time, body, commit), newest last. Its summary comment is edited in place and names the
    commit it read up to."""
    out = [(r["submittedAt"], r["body"] or "", (r.get("commit") or {}).get("oid")) for r in nodes(pr["reviews"]) if login(r) == BOT and r["submittedAt"]]
    for c in nodes(pr["comments"]):
        if login(c) == BOT and "No actionable comments" in c["body"]:
            m = re.search(r"between [0-9a-f]{40} and ([0-9a-f]{40})", c["body"])
            out.append((c["updatedAt"], "", m and m[1]))
    return sorted((x for x in out if not since or ts(x[0]) > ts(since)), key=lambda x: ts(x[0]))


def review_enabled(repo): return repo.casefold() != "sumit1993/rig"


def needs_review(pr, c):
    """An explicit re-review requires the cleared commit or a later one."""
    if not (c and c["again"]): return SKIP not in labels(pr) and not reviews(pr)
    line = [n["commit"]["oid"] for n in nodes(pr["commits"])]
    fresh = line[line.index(c["sha"]):] if c["sha"] in line else line
    return not any(sha in fresh for _, _, sha in reviews(pr, c["at"]))


def contexts(commit): return nodes((commit.get("statusCheckRollup") or {}).get("contexts"))


def red(pr, ignore=None):
    """Failed checks. `ignore` is `ignore_checks` in flow.json: a regex for checks that aren't about the code."""
    all_ = [c for n in nodes(pr["checks"]) for c in contexts(n["commit"])]
    cancelled = lambda c: (c.get("checkSuite") or {}).get("conclusion") == "CANCELLED"
    # A cancelled run fails its gate job too; the newer run of that check answers for it. A check that passed only on a rerun stays red.
    replaced = lambda c: cancelled(c) and any(x.get("name") == c["name"] and not cancelled(x) and (x.get("startedAt") or "") > (c.get("startedAt") or "") for x in all_)
    names = [c.get("name") or c["context"] for c in all_
             if (c.get("conclusion") in ("FAILURE", "TIMED_OUT") or c.get("state") in ("FAILURE", "ERROR")) and not replaced(c)]
    return [n for n in names if n not in (CONTEXT, "CodeRabbit") and not (ignore and re.match(ignore, n))]


def base_tip(repo, branch):
    return gh("api", f"repos/{repo}/git/ref/heads/{quote(branch)}", "--jq", ".object.sha").strip()


def tree_paths(repo, sha):
    got = json.loads(gh("api", f"repos/{repo}/git/trees/{sha}?recursive=1", timeout=120))
    if got["truncated"] is not False: raise ValueError("GitHub cut a tree short")
    if not isinstance(got["tree"], list): raise ValueError("expected a list of tree entries")
    paths = [e["path"] for e in got["tree"]]
    if not all(isinstance(p, str) and p for p in paths): raise ValueError("a tree is malformed")
    return paths


def ordered_entries(repo, pr, folders):
    """(folder, added, on the base now) by numbered entry, from whole trees: a diff is cut short on a large PR."""
    head, base = pr["headRefOid"], pr["baseRefName"]
    tip = base_tip(repo, base)
    compared = json.loads(gh("api", f"repos/{repo}/compare/{tip}...{head}?per_page=1"))
    fork = compared["merge_base_commit"]["sha"]
    if compared["base_commit"]["sha"] != tip or not all(re.fullmatch("[0-9a-f]{40}", x) for x in (tip, fork)):
        raise ValueError("GitHub compared other commits")
    trees = {sha: tree_paths(repo, sha) for sha in {fork, head, tip}}
    now_ = json.loads(gh("api", f"repos/{repo}/pulls/{pr['number']}"))
    if (now_["head"]["sha"], now_["base"]["ref"], base_tip(repo, base)) != (head, base, tip): raise ValueError("it or its base moved")
    for folder in folders:
        folder = folder.strip("/") + "/"
        old, new, there = ({p[len(folder):].split("/")[0] for p in trees[sha] if p.startswith(folder) and p[len(folder):][:1].isdigit()}
                           for sha in (fork, head, tip))
        yield folder, new - old - there, there


def order_hold(repo, pr, s):
    """`ordered_paths` in flow.json: folders whose numbered entries run in order, such as migrations. A new one must sort
    after the newest on the base as it is now; the PR's own checks ran against an older base."""
    if not s.get("ordered_paths"): return ""
    try: entries = list(ordered_entries(repo, pr, s["ordered_paths"]))
    except (RuntimeError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError) as e:
        return f"the order of its migrations is unknown: {e}"
    number = lambda n: int(re.match(r"\d+", n)[0])
    for _, new, there in entries:
        last = max(there, key=number, default=None)
        late = sorted((n for n in new if last and number(n) <= number(last)), key=number)
        if late: return f"{late[0]} sorts before {last} on {pr['baseRefName']}: rename it after taking the base in"
        if new and SKIP in labels(pr) and not reviews(pr): return f"a migration is always reviewed: remove {SKIP}"
    return ""


def base_hold(repo, pr, s):
    """What the base branch holds this PR for, or "". Each required check counts at its newest finished run, so a
    commit still in CI can't hide a failure before it."""
    base = pr["baseRefName"]
    rules = json.loads(gh("api", f"repos/{repo}/rules/branches/{quote(base, safe='')}"))
    if any(x["type"] == "merge_queue" for x in rules): return f"{base} has a merge queue: enqueue it there"
    if late := order_hold(repo, pr, s): return late
    if "p0" in labels(pr): return ""
    need = {c["context"] for x in rules if x["type"] == "required_status_checks" for c in x["parameters"]["required_status_checks"]}
    ref = query(repo, 'ref(qualifiedName:%s){target{...on Commit{history(first:15){nodes{%s}}}}}' % (json.dumps("refs/heads/" + base), CHECKS))["ref"]
    for commit in nodes(ref["target"]["history"]):
        for c in contexts(commit):
            name, end = c.get("name") or c.get("context"), c.get("conclusion") or c.get("state")
            # A run a newer push cancelled fails its gate job too, and says nothing about the code.
            if name not in need or (c.get("checkSuite") or {}).get("conclusion") == "CANCELLED": continue
            if end in ("FAILURE", "TIMED_OUT", "ERROR"): return f"{base} is red ({name}): only p0 merges"
            if end == "SUCCESS": need = need - {name}
    return ""


def holds(repo, pr, s, who):
    """Everything between this PR and a merge, as text. Required checks and open threads are GitHub's to refuse too."""
    held, c, out = labels(pr) & HOLD, clearance(pr, who), []
    if s.get("auto_merge") is not True: out.append("auto_merge is not true in flow.json")
    if s.get("merge_method", "merge") not in ("merge", "squash", "rebase"): out.append(f"merge_method {s['merge_method']!r} in flow.json is unknown")
    if pr["state"] != "OPEN": out.append("not open")
    if pr["isDraft"]: out.append("a draft")
    if automatic(pr): out.append("a release or bot PR")
    if held: out.append("labelled " + ", ".join(sorted(held)))
    if (e := pr.get("stackEntry")) and pr["baseRefName"] != e["stack"]["baseRefName"]: out.append(f"stacked on {pr['baseRefName']}: only the bottom of a stack merges")
    if review_enabled(repo) and needs_review(pr, c):
        since = ts(c["at"]) if c and c["again"] else None
        out.append("CodeRabbit file limit exceeded" if over_file_limit(pr, since) else "not reviewed yet")
    if failed := red(pr, s.get("ignore_checks")): out.append("red: " + ", ".join(sorted(set(failed))))
    if not all(t["isResolved"] for t in nodes(pr["reviewThreads"])): out.append("an open review thread")
    if not c: out.append("not cleared")
    else:
        same = still_cleared(repo, pr, c)
        if not same: out.append("its diff could not be read" if same is None else "changed since it was cleared")
        # A finding outside the diff has no thread, so nothing on GitHub holds the merge for it.
        if any(re.search(r'alt="outside diff"|outside diff range', body, re.I) for _, body, _ in reviews(pr, c["at"])): out.append("a finding outside the diff: read it, then clear again")
    if not out and pr["mergeStateStatus"] not in ("CLEAN", "UNSTABLE", "HAS_HOOKS"): out.append(f"GitHub says {pr['mergeStateStatus']}")
    return out


def check(repo, pr):
    """Print how the PR's body compares with the PR; returns the number of faults."""
    faults, notes = handoff.check(gh, repo, pr)
    for line in [*("  " + x for x in notes), *("REFUSED: " + x for x in faults)]: print(line)
    return len(faults)


def clear(repo, n, sha, again, chose=None):
    pr = one(repo, n)
    if pr["headRefOid"] != sha: raise Refused(f"#{n} is at {pr['headRefOid']}, not {sha}: check the new head first")
    if automatic(pr): raise Refused(f"#{n} is a release or bot PR")
    if check(repo, pr) and not chose: raise Refused(f"#{n} is not cleared: its handoff does not hold")
    if chose: say(f"#{n} cleared on the operator's word: {chose}")
    diff = diff_of(repo, pr); h = diff and fingerprint(diff)
    if h is None and pr["changedFiles"] < 300: raise Refused(f"could not read the diff of #{n}, try again")
    mark(repo, sha, "success", f"#{n} content {h or 'unhashed'}{', review again' if again else ''}")
    say(f"#{n} cleared at {sha[:9]}{'' if h else ', for this commit only: too large to hash'}")


def flag_changed(repo, prs, s, who, dry):
    """Turn GitHub's auto-merge off, and `rig/cleared` red where the content changed since, which wakes whoever watches
    the PR. Returns errors."""
    bad = 0
    for pr in prs:
        c, n, head = clearance(pr, who), pr["number"], pr["headRefOid"]
        try:
            if pr["autoMergeRequest"] and s.get("auto_merge") is True and not automatic(pr):
                say(f"#{n} GitHub's auto-merge turned off{' (dry run)' if dry else ''}: this script merges it")
                if not dry: gh("pr", "merge", str(n), "-R", repo, "--disable-auto")
            if not c or still_cleared(repo, pr, c) is not False: continue
            here = [x["commit"]["status"]["context"] for x in nodes(pr["commits"]) if x["commit"]["oid"] == head and (x["commit"].get("status") or {}).get("context")]
            if here and here[0]["state"] != "SUCCESS": continue
            say(f"#{n} changed since it was cleared at {c['sha'][:9]}{' (dry run)' if dry else ''}")
            if not dry: mark(repo, head, "failure", f"#{n} changed since it was cleared at {c['sha'][:9]}")
        except (RuntimeError, subprocess.TimeoutExpired) as e: bad += 1; say(f"error: #{n}: {e}")
    return bad


def merge_stacked(repo, pr, method, subject):
    """GitHub merges a PR of a stack only in the background, so say what its result says and no more."""
    n = pr["number"]; url = f"repos/{repo}/pulls/{n}/merge-async"
    try: r = json.loads(gh("api", "-X", "PUT", url, "-f", "sha=" + pr["headRefOid"], "-f", "merge_method=" + method, "-f", "commit_title=" + subject))
    except RuntimeError as e:
        if "HTTP 409" not in str(e): raise
        return say(f"#{n} not merged yet: an earlier request is still running")
    uuid = r["details"].get("uuid")
    for _ in range(20):
        if r["status"] != "pending": break
        time.sleep(3); r = json.loads(gh("api", f"{url}/{uuid}"))
    if r["status"] == "failed": raise RuntimeError(f"GitHub did not merge it: {r['details'].get('message')}")
    say(f"#{n} " + {"merged": "merged", "enqueued": "is in the merge queue, not merged yet"}.get(r["status"], "not merged yet: GitHub is still working on it"))


def merge_one(repo, prs, s, who, dry):
    """Merge the first PR nothing holds; returns errors. One a pass, so each merge is judged against the default branch it lands on."""
    bad = 0
    for pr in sorted(prs, key=lambda p: ("p0" not in labels(p), p["number"])):
        n = pr["number"]
        try:
            if holds(repo, pr, s, who): continue
            pr = one(repo, n)  # the list is seconds old: a hold or a push may have come since
            if held := holds(repo, pr, s, who) or [h for h in [base_hold(repo, pr, s)] if h]: say(f"#{n} waits: {'; '.join(held)}"); continue
            say(f"#{n} {'would be merged' if dry else 'merging'} at {pr['headRefOid'][:9]}")
            method, subject = s.get("merge_method", "merge"), f"{pr['title']} (#{n})"
            if dry: pass
            elif pr.get("stackEntry"): merge_stacked(repo, pr, method, subject)
            else: gh("pr", "merge", str(n), "-R", repo, "--" + method, "--match-head-commit", pr["headRefOid"], "--subject", subject)
            break
        except (RuntimeError, subprocess.TimeoutExpired) as e: bad += 1; say(f"error: #{n}: {e}")  # the next one may still go
    return bad


# --- one review request at a time ---

def is_request(c): return c["body"].strip().lower() in (ASK, "@coderabbitai full review")


def over_file_limit(pr, since=None):
    return any(login(c) == BOT and (since is None or ts(c["updatedAt"]) >= since)
               and re.search(r"Review skipped:\s*[\d,]+ files exceed the limit of \d+", c["body"], re.I)
               for c in nodes(pr["comments"]))


def retry_after(pr, since):
    """Use the refusal time, including when the first review started outside Rig."""
    signals = [(ts(c["updatedAt"]), c["body"]) for c in nodes(pr["comments"])
               if login(c) == BOT and "## Walkthrough" not in c["body"]]
    for n in nodes(pr["checks"]):
        for c in contexts(n["commit"]):
            name = c.get("name") or c.get("context") or ""
            at = c.get("startedAt") or c.get("createdAt")
            if at and ("coderabbit" in name.lower() or name.lower() == "review rate limited"):
                signals.append((ts(at), name + " " + (c.get("description") or "")))
    until = []
    for at, text in signals:
        if at < since or not re.search(r"review rate limited|rate limited by coderabbit|rate limit exceeded|review limit reached", text, re.I):
            continue
        h, m = re.search(r"(\d+)\s*hours?", text, re.I), re.search(r"(\d+)\s*minutes?", text, re.I)
        minutes = (int(h[1]) * 60 if h else 0) + (int(m[1]) + 1 if m else 0)
        until.append(at + dt.timedelta(minutes=max(5, minutes or 15)))
    return max(until, default=None)


def automatic_review(repo, clearance):
    return repo.casefold() == "prismalens/prismalens" and not (clearance and clearance["again"])


def fallback_due(pr, requests, t):
    """Give the automatic review a chance after opening or leaving draft."""
    ready = max([ts(pr["createdAt"]), *(ts(e["createdAt"]) for e in nodes(pr.get("readyEvents")))])
    requests = [at for at in requests if at >= ready]
    since = max([ready, *requests])
    if over_file_limit(pr, since): return False
    if any(word in pr["title"].lower() for word in ("wip", "version packages", "docs:", "docs(", "chore(main): release", "-minor-patch group")):
        return False
    for n in nodes(pr["checks"]):
        for c in contexts(n["commit"]):
            name = c.get("name") or c.get("context")
            if name == "CodeRabbit" and (c.get("state") == "PENDING" or "name" in c and not c.get("conclusion")):
                at = c.get("startedAt") or c.get("createdAt")
                if not at or t - ts(at) < UNANSWERED: return False
    if until := retry_after(pr, since): return t >= until
    return len(requests) < 2 and t - since >= UNANSWERED


def ready_for_review(pr, ignore=None):
    """Reviews are scarcer than runners, so a running check doesn't hold one; a red check or an open thread does, and so does a PR put aside."""
    return not pr["isDraft"] and not labels(pr) & {"blocked", "parked"} and not red(pr, ignore) and all(t["isResolved"] for t in nodes(pr["reviewThreads"]))


def next_review(repo, prs, state, t, ignore=None, who=""):
    """One pass over the queue; changes `state`. Returns (number to ask on or None, log lines)."""
    if not review_enabled(repo): return None, []
    log, q, open_ = [], state["queue"], {pr["number"]: pr for pr in prs}
    mine = lambda k: k.startswith(repo + "#")
    num = lambda k: int(k.split("#")[1])
    for k in [k for k in q if mine(k) and num(k) not in open_]: q.remove(k); log.append(f"{k} is no longer open, dropped")
    for pr in prs:  # PR state is the trigger, not a message from whoever built it
        c = clearance(pr, who); since = ts(c["at"]) if c and c["again"] else None
        k, before = f"{repo}#{pr['number']}", [at for at in (ts(x["createdAt"]) for x in nodes(pr["comments"]) if is_request(x)) if not since or at > since]
        if automatic_review(repo, c):
            due = not automatic(pr) and ready_for_review(pr, ignore) and needs_review(pr, c) and fallback_due(pr, before, t)
            if not due and k in q: q.remove(k)
            if due and k not in q: q.append(k); log.append(f"{k} missing automatic review, queued")
            continue
        if k in q and SKIP in labels(pr) and not needs_review(pr, c):
            q.remove(k); log.append(f"{k} no longer needs review, dropped")
        if k not in q and not pr["isDraft"] and not automatic(pr) and needs_review(pr, c) \
                and (not before or len(before) == 1 and t - before[0] > UNANSWERED and not over_file_limit(pr, before[0])): q.append(k); log.append(f"{k} queued")
    fly = state.get("inflight")
    if fly and mine(fly["key"]):
        pr = open_.get(num(fly["key"]))
        c = clearance(pr, who) if pr else None
        until = retry_after(pr, ts(fly["at"])) if pr and needs_review(pr, c) else None
        if until is not None:
            state.update(not_before=until.isoformat(), inflight=None)
            if not automatic_review(repo, c) and fly["key"] not in q: q.insert(0, fly["key"])
            log.append(f"{fly['key']} rate limited, next try after {until.isoformat()}")
        elif pr and over_file_limit(pr, ts(fly["at"])):
            state["inflight"] = None
            log.append(f"{fly['key']} exceeds the CodeRabbit file limit, review still required")
        elif not pr or reviews(pr, fly["at"]) or t - ts(fly["at"]) > 3 * GAP: state["inflight"] = None
        else: return None, log  # one review at a time: wait for its answer, half an hour at most
    elif fly and t - ts(fly["at"]) <= 3 * GAP: return None, log  # another repo's, and its own pass reads the answer
    if state.get("not_before") and t < ts(state["not_before"]): return None, log
    asked = [ts(c["createdAt"]) for pr in prs for c in nodes(pr["comments"]) if is_request(c)]
    if any(t - a < GAP for a in asked): state["not_before"] = (max(asked) + GAP).isoformat(); return None, log
    for k in q:
        if mine(k) and ready_for_review(open_[num(k)], ignore):
            q.remove(k); state.update(inflight={"key": k, "at": t.isoformat()}, not_before=(t + GAP).isoformat())
            return num(k), log
    return None, log


class Queue:
    """The queue file under a lock. A lock older than 30 seconds belongs to a run that was stopped."""
    def __init__(self): self.lock = STATE.with_suffix(".lock")
    def __enter__(self):
        STATE.parent.mkdir(parents=True, exist_ok=True)
        for _ in range(100):
            try: os.close(os.open(self.lock, os.O_CREAT | os.O_EXCL)); break
            except FileExistsError:
                try:
                    if time.time() - self.lock.stat().st_mtime > 30: self.lock.unlink(missing_ok=True); continue
                except FileNotFoundError: continue
                time.sleep(0.3)
        else: raise Refused("the review queue is locked")
        try:
            self.data = json.loads(STATE.read_text("utf-8")) if STATE.exists() else {"queue": []}
            if not isinstance(self.data, dict) or not isinstance(self.data.get("queue"), list): raise ValueError("it holds no queue")
        except ValueError as e: self.lock.unlink(missing_ok=True); raise Refused(f"cannot read {STATE}: {e}")
        return self
    def save(self):
        tmp = STATE.with_suffix(".tmp"); tmp.write_text(json.dumps(self.data, indent=1), "utf-8"); tmp.replace(STATE)
    def __exit__(self, *_): self.lock.unlink(missing_ok=True)


def limited(pr, types):
    """Whether this PR needs one of the ready places: `types` is `limited_types` in flow.json, read from the title."""
    m = re.match(r"\s*([A-Za-z]+)(\([^)]*\))?!?:", pr["title"])
    return types is None or not m or m[1].lower() in types


def load(repo, prs, s, who, queue, not_before=None):
    """Report ready PRs, draft labels and configured build capacity independently."""
    limits = {k: s.get(k) for k in ("ready_prs", "build_lanes")}
    for k, v in limits.items():
        if v is not None and (type(v) is not int or v < 0): raise Refused(f"{k} in flow.json is not a whole number")
    places, lanes = limits["ready_prs"], limits["build_lanes"]
    types = s.get("limited_types")
    if types is not None:
        if not isinstance(types, list) or not all(isinstance(t, str) and re.fullmatch("[A-Za-z]+", t) for t in types): raise Refused("limited_types in flow.json is not a list of words")
        types = [t.lower() for t in types]
    prs = sorted((p for p in prs if not automatic(p)), key=lambda p: p["number"])
    ready, drafts = [p for p in prs if not p["isDraft"]], [p for p in prs if p["isDraft"]]
    waiting = [p for p in drafts if not labels(p) & HOLD]
    names = lambda ps: f"{len(ps)}" + (" (" + ", ".join(f"#{p['number']}" for p in ps) + ")" if ps else "")
    stuck = [p for p in ready if red(p, s.get("ignore_checks")) or not all(t["isResolved"] for t in nodes(p["reviewThreads"]))]
    mine = [k for k in queue if k.startswith(repo + "#")]
    held, free = [p for p in ready if limited(p, types)], [p for p in ready if not limited(p, types)]
    out = [f"ready: {names(held)}" + (f" of {places} places" if places is not None else ", no limit set"),
           *([f"ready, no limit: {names(free)}"] if types is not None else []),
           f"drafts without hold labels: {names(waiting)}; held by a label: {names([p for p in drafts if p not in waiting])}",
           f"ready but red or with an open thread: {names(stuck)}",
           f"ready but not cleared: {names([p for p in ready if not clearance(p, who)])}",
           f"review queue: {len(mine)}" + (f", next request after {not_before}" if not_before and ts(not_before) > now() else ""),
           "build lanes: " + (f"at most {lanes}" if lanes is not None else "no limit set")]
    return out


# --- the board: a card follows its pull requests ---

def board(plan, *args):
    """Run Backlog.md in the project's board folder, `plan` in flow.json."""
    exe = shutil.which("backlog")
    if not exe: raise RuntimeError("the backlog command is not installed")
    r = subprocess.run([exe, *args], capture_output=True, text=True, encoding="utf-8", timeout=30, stdin=subprocess.DEVNULL,
                       env={**os.environ, "BACKLOG_CWD": str(Path(plan).expanduser()), "NO_COLOR": "1"}, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if r.returncode: raise RuntimeError(f"backlog {' '.join(args[:3])}: {(r.stderr or r.stdout).strip()[:300]}")
    return r.stdout


def pr_states(repo, numbers):
    """One call each, so a link to a PR that doesn't exist can't hide the others."""
    out = {}
    for n in numbers:
        try: p = json.loads(gh("api", f"repos/{repo}/pulls/{n}"))
        except RuntimeError as e:
            if "HTTP 404" not in str(e): raise
            continue
        out[n] = "MERGED" if p["merged_at"] else p["state"].upper()
    return out


def linked_prs(repo, c):
    link = re.compile(rf"https://github\.com/{re.escape(repo)}/pull/(\d+)", re.I)
    return {int(m[1]) for r in c.get("references") or [] if (m := link.match(r))}


def cards(repo, prs, s):
    """Every card that isn't done, as (card, state). State is what its PRs say: "review", "draft", "done", why it needs a
    person, or None when it links no PR or one can't be read."""
    plan = s["plan"]
    if not isinstance(plan, str) or not plan.strip(): raise RuntimeError("plan in flow.json is not a folder")
    try: found = json.loads(board(plan, "task", "list", "--json", "--exclude-status", "Done"))["tasks"]
    except (ValueError, KeyError, TypeError) as e: raise RuntimeError(f"cannot read the board in {plan}: {e!r}")
    linked = {c["id"]: linked_prs(repo, c) for c in found}
    open_ = {p["number"]: p for p in prs}
    ask = sorted({n for ns in linked.values() if not ns & open_.keys() for n in ns})
    ended = pr_states(repo, ask) if ask else {}
    def state(c):
        ns = linked[c["id"]]
        if here := ns & open_.keys(): return "draft" if all(open_[n]["isDraft"] for n in here) else "review"
        if not ns or any(ended.get(n) not in ("MERGED", "CLOSED") for n in ns): return None
        if not any(ended[n] == "MERGED" for n in ns): return "its PR was closed without merging"
        left = (c.get("acceptanceCriteriaCount") or 0) - (c.get("acceptanceCriteriaCompleted") or 0)
        return f"its PR has merged, with {left} checks still open" if left > 0 else "done"
    return [(c, state(c)) for c in found]


def move_cards(repo, prs, s, dry):
    """Move each card to where its PRs are; returns errors. A merge doesn't finish a card with open checks: that goes back to
    In Progress, once, for a person to look at."""
    if "plan" not in s: return 0
    try: all_ = cards(repo, prs, s)
    except (RuntimeError, subprocess.TimeoutExpired) as e: say(f"error: board: {e}"); return 1
    bad = 0
    for c, state in all_:
        to, why = {"review": "In Review", "done": "Done"}.get(state), []
        if state in (None, "draft"): continue
        if not to:
            if c["status"] != "In Review": continue
            to, why = "In Progress", ["--append-notes", state[0].upper() + state[1:] + "."]
        if to == c["status"]: continue
        say(f"{c['id']} {'would move' if dry else 'moves'} to {to}{': ' + state if why else ''}")
        try: dry or board(s["plan"], "task", "edit", c["id"], "-s", to, *why)
        except (RuntimeError, subprocess.TimeoutExpired) as e: bad += 1; say(f"error: {c['id']}: {e}")
    return bad


def board_lines(repo, prs, s):
    """The board at a glance. It warns and never refuses: what gets built is the operator's choice."""
    if "plan" not in s: return []
    try: all_, done = cards(repo, prs, s), json.loads(board(s["plan"], "task", "list", "--json", "--status", "Done"))["tasks"]
    except (RuntimeError, subprocess.TimeoutExpired, ValueError, KeyError) as e: return [f"the board could not be read: {e}"]
    open_ = {p["number"] for p in prs}
    names = lambda cs: f"{len(cs)}" + (" (" + ", ".join(c["id"] for c in cs) + ")" if cs else "")
    old = lambda c: now() - ts(c.get("updatedAt") or c["createdAt"]) > dt.timedelta(days=30)
    def assignment(c):
        owner = ", ".join(c.get("assignees") or []) or "unassigned"
        links = " ".join(f"#{n}" for n in sorted(linked_prs(repo, c) & open_))
        return f"{c['id']} | {owner} | {links or 'no open PR'}"
    return [*(assignment(c) for c, _ in all_ if c["status"] in ("In Progress", "In Review")),
            f"in progress, but every PR has ended: {names([c for c, x in all_ if c['status'] == 'In Progress' and x and x.startswith('its PR')])}",
            f"done, but a PR is still open: {names([c for c in done if linked_prs(repo, c) & open_])}",
            f"cards with open questions: {names([c for c, _ in all_ if c.get('openQuestionCount')])}",
            f"untouched for 30 days, to review: {names([c for c, _ in all_ if c['status'] not in ('In Progress', 'In Review') and old(c)])}"]



def reconcile(repo, tasks, prs, local, remote, lanes):
    """Observations only. A matching branch or a cited PR never establishes ownership."""
    index = {c["id"]: c for c in tasks}
    threads = {t["threadId"]: t for t in lanes}
    refs, rows, by_branch, pulls, waiting = {}, {}, {}, {}, {}
    for p in prs:
        n, branch = p["number"], p["headRefName"]
        source = (p.get("headRepository") or {}).get("nameWithOwner")
        if source and source.lower() == repo.lower(): by_branch.setdefault(branch, []).append(n)
        commits = nodes(p.get("commits"))
        commit = commits[-1]["commit"] if commits else {}
        ci = (commit.get("statusCheckRollup") or {}).get("state") if commit.get("oid") == p["headRefOid"] else None
        pulls[n] = dict(title=p["title"], state="DRAFT" if p["state"] == "OPEN" and p["isDraft"] else p["state"],
                        merged=(p.get("mergeCommit") or {}).get("oid"), source=source, branch=branch, head=p["headRefOid"], base=p["baseRefName"], ci=ci)
    recovery = {}
    for ident, c in index.items():
        issues, holds, deps, seen = [], [], set(), set()
        at = ident
        while at:
            if at in seen or at not in index:
                holds.append(at)
                issues.append("parent cycle or missing card: " + at)
                break
            seen.add(at)
            parent = index[at]
            if (set(parent.get("labels") or []) & {"paused", "on-hold", "blocked", "needs-operator"}
                    or parent.get("openQuestionCount") or parent.get("archived")):
                holds.append(at)
            deps.update(parent.get("dependencies") or [])
            at = parent.get("parentTaskId")
        blocked = sorted(d for d in deps if index.get(d, {}).get("status") != "Done")
        if c["status"] != "Done":
            for d in blocked: waiting.setdefault(d, []).append(ident)
        links = c.get("references") or []
        cited = {int(m[1]) for link in links if (m := re.fullmatch(
            rf"https://github\.com/{re.escape(repo)}/pull/(\d+)/?", link, re.I))}
        for n in cited: refs.setdefault(n, []).append(ident)
        foreign = [link for link in links if re.match(r"https://github\.com/[^/]+/[^/]+/pull/\d+", link, re.I)
                   and not link.lower().startswith(f"https://github.com/{repo.lower()}/")]
        matched, pins = [], {}
        for link in links:
            if m := re.fullmatch(r"branch:(.+)@([0-9a-f]{7,64})", link): pins[m[1]] = m[2]
            key = unquote(link.split("/", 4)[-1]) if link.startswith("t3-thread://v2/") else link
            if link.startswith("t3-thread://v2/") and key not in threads and lanes:
                matched.append("unknown")
            if key in threads:
                t = threads[key]
                matched.append(t["status"])
                if t.get("branch"): pins.setdefault(t["branch"], None)
        if foreign and pins:
            pins.clear()
            if cited: issues.append("multiple repositories: verify branch origin")
        candidates, branches = set(), {}
        for branch, pin in pins.items():
            tip, published = (local or {}).get(branch), (remote or {}).get(branch)
            branches[branch] = dict(pin=pin, local=tip, remote=published)
            candidates.update(by_branch.get(branch, []))
            if local is not None and not tip: issues.append("no local branch: " + branch)
            if pin and tip and not tip.startswith(pin): issues.append("stale pin: " + branch)
            if remote is not None and tip and not published and not (pin and tip.startswith(pin) and c["status"] == "Done"): issues.append("no remote branch: " + branch)
            if tip and published and tip != published: issues.append("local and remote differ: " + branch)
        states = {pulls.get(n, {}).get("state") for n in cited}
        if None in states: issues.append("unverified PR reference")
        if c["status"] == "Done" and states & {"OPEN", "DRAFT"}: issues.append("open PR referenced by Done card")
        left = (c.get("acceptanceCriteriaCount") or 0) - (c.get("acceptanceCriteriaCompleted") or 0)
        if "MERGED" in states and left: issues.append("merged reference with open criteria")
        if matched and set(matched) == {"completed"} and not foreign and not cited and not any(
                b["pin"] and (b["local"] or "").startswith(b["pin"]) for b in branches.values()):
            issues.append("completed lane without handoff evidence")
        if c["status"] in ("In Progress", "In Review") and not foreign and not cited and not pins:
            issues.append("no structured branch or PR evidence")
        if c["status"] == "Done" and left: issues.append("unfinished criteria")
        if c.get("isBlocked") and not blocked and not holds: holds.append(ident)
        if c["status"] in ("In Progress", "In Review") and not holds and not blocked:
            ended = matched and set(matched) <= {"completed", "failed", "interrupted", "cancelled", "rolled_back"}
            if ended or (not matched and not c.get("assignees")):
                reason = "linked runs ended" if ended else "no recorded assignee"
                issues.append(reason)
                recovery[ident] = dict(reason=reason, references=sorted(cited), owners=c.get("assignees") or [])
        rows[ident] = dict(title=c["title"], status=c["status"], owners=c.get("assignees") or [],
                           milestone=c.get("milestone"), questions=c.get("openQuestionCount", 0),
                           references=sorted(cited), external=foreign, candidates=sorted(candidates - cited), branches=branches,
                           lanes=matched, holds=holds, waiting=blocked, issues=issues)
    staged = {k: [b for b, tip in v["branches"].items() if tip["local"] and tip["pin"]
                  and tip["local"].startswith(tip["pin"]) and not tip["remote"]]
              for k, v in rows.items() if remote is not None and v["status"] == "Done"}
    staged = {k: b for k, b in staged.items() if b}
    prep = {k: sorted(set(index[k].get("dependencies") or []) & staged.keys())
            for k, v in rows.items() if v["waiting"] and not v["holds"] and v["status"] == "To Do"}
    return dict(cards=rows, recovery=recovery, pulls=pulls, staged=staged, prepared={k: ids for k, ids in prep.items() if ids},
                failed=[n for n, p in pulls.items() if p["state"] in ("OPEN", "DRAFT") and p["ci"] in ("FAILURE", "ERROR")],
                shared={str(n): ids for n, ids in refs.items() if len(ids) > 1},
                uncited=sorted(n for n in pulls.keys() - refs.keys() if pulls[n]["state"] in ("DRAFT", "OPEN")),
                dependencies=waiting, ready=[k for k, v in rows.items() if v["status"] == "To Do"
                    and not v["holds"] and not v["waiting"] and index[k].get("isReady", True)],
                exceptions={k: v["issues"] for k, v in rows.items() if v["issues"]})


def report_pulls(repo, tasks):
    fields = ("number title state isDraft headRefName headRefOid baseRefName headRepository{nameWithOwner} mergeCommit{oid} "
              "commits(last:1){nodes{commit{oid statusCheckRollup{state}}}}")
    pulls, after = {}, "null"
    while True:
        page = query(repo, "pullRequests(states:OPEN,first:50,after:%s){pageInfo{hasNextPage endCursor} nodes{%s}}" % (after, fields))["pullRequests"]
        pulls.update((p["number"], p) for p in nodes(page))
        if not page["pageInfo"]["hasNextPage"]: break
        after = json.dumps(page["pageInfo"]["endCursor"])
    missing = sorted({n for c in tasks for n in linked_prs(repo, c)} - pulls.keys())
    for i in range(0, len(missing), 25):
        batch = " ".join("p%d:pullRequest(number:%d){%s}" % (n, n, fields) for n in missing[i:i+25])
        for p in query(repo, batch).values():
            if p: pulls[p["number"]] = p
    return list(pulls.values())


def branch_tips(remote):
    cmd = ["ls-remote", "--heads", "origin"] if remote else ["for-each-ref", "--format=%(objectname)%09%(refname)", "refs/heads"]
    out = subprocess.run(["git", *cmd], capture_output=True, text=True, encoding="utf-8", check=True,
                         timeout=30, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    return {ref.removeprefix("refs/heads/"): oid for oid, ref in (line.split("\t") for line in out.stdout.splitlines())}


def installed_evidence(installed, remote, pulls):
    def git(*args):
        return subprocess.run(["git", *args], capture_output=True, text=True, timeout=30, check=True).stdout.strip()
    if not re.fullmatch("[0-9a-fA-F]{7,64}", installed): raise Refused("expected an installed commit SHA")
    if git("rev-parse", "--is-shallow-repository") != "false": raise Refused("incomplete git history")
    head = git("symbolic-ref", "--short", "refs/remotes/origin/HEAD").removeprefix("origin/")
    base = remote[head]
    app = git("rev-parse", "--verify", installed + "^{commit}")
    for name, oid in (("installed", app), ("default", base)):
        history = set(git("rev-list", oid).splitlines())
        for p in pulls.values(): p[name] = p["head"] in history or p["merged"] in history
    return dict(installed=app, defaultBranch=head, defaultHead=base, behind=int(git("rev-list", "--count", app+".."+base)))


def report(repo, lanes, as_json, installed):
    errors = {}
    def read(name, fn, fallback):
        try: return fn()
        except (RuntimeError, Refused, OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as e:
            errors[name] = str(e)[:300]
            return fallback
    def tasks():
        plan = settings(repo).get("plan")
        if not plan: raise Refused("no board configured")
        return json.loads(board(plan, "task", "list", "--json"))["tasks"]
    cards_now = read("board", tasks, [])
    local = remote = None
    if read("origin", origin, "").lower() == repo.lower():
        local = read("local", lambda: branch_tips(False), None)
        remote = read("remote", lambda: branch_tips(True), None)
    else: errors.setdefault("origin", "run from the project's checkout to compare branches")
    pulls = read("github", lambda: report_pulls(repo, cards_now), [])
    data = reconcile(repo, cards_now, pulls, local, remote, lanes)
    data.update(repo=repo, observed=now().isoformat(), errors=errors)
    if installed and remote is not None:
        data["build"] = read("installed", lambda: installed_evidence(installed, remote, data["pulls"]), None)
    if "board" in errors or "github" in errors: data["uncited"] = None
    if as_json: print(json.dumps(data))
    else:
        for name, error in errors.items(): print(f"Unavailable {name}: {error}")
        print(f"{repo}: {len(cards_now)} cards, {len(pulls)} open or referenced PRs")
        if data.get("build"):
            build = data["build"]
            print(f"Installed {build['installed'][:10]} lacks {build['behind']} commits from {build['defaultBranch']} {build['defaultHead'][:10]}")
        for m in sorted({c["milestone"] for c in data["cards"].values() if c["milestone"]}):
            states = [c["status"] for c in data["cards"].values() if c["milestone"] == m]
            print(f"{m}: {states.count('Done')}/{len(states)} done")
        for n, p in data["pulls"].items():
            if p["state"] in ("OPEN", "DRAFT") or (p.get("installed") and not p.get("default")):
                ids = [k for k, v in data["cards"].items() if n in v["references"]]
                evidence = f" | installed {p['installed']}, default {p['default']}" if data.get("build") else ""
                print(f"#{n} {p['title']} | {p['state']} {p['head'][:10]} CI {p['ci'] or '?'} | references {', '.join(ids) or '-'}{evidence}")
        for k, v in data["cards"].items():
            parts = v["issues"][:]
            if k in data["staged"]: parts.append("pinned local work: " + ", ".join(data["staged"][k]))
            if v["candidates"]: parts.append(f"possible PRs {v['candidates']}")
            if v["questions"]: parts.append(f"questions {v['questions']}")
            if k in data["prepared"]: parts.append("staged inputs " + ", ".join(data["prepared"][k]) + ", waiting for " + ", ".join(v["waiting"]))
            if k in data["ready"]: parts.append("dependencies clear")
            if v["holds"] and v["status"] != "Done": parts.append("held by " + ", ".join(v["holds"]))
            if parts: print(f"{k} {v['title']} | {', '.join(v['owners']) or '-'} | " + "; ".join(parts))
        for k, ids in data["dependencies"].items(): print(f"{k} blocks {', '.join(ids)}")
    return int(bool(errors))

def tick(repo, dry):
    prs, who, s = every(repo), me(), settings(repo)
    bad = flag_changed(repo, prs, s, who, dry) + merge_one(repo, prs, s, who, dry)
    with Queue() as q:
        n, log = next_review(repo, prs, q.data, now(), s.get("ignore_checks"), who)
        if not dry: q.save()  # before asking, so a crash can never ask twice
    for line in log: say(line)
    if n: say(f"review {'would be ' if dry else ''}requested on #{n}")
    if n and not dry: gh("pr", "comment", str(n), "-R", repo, "--body", ASK)
    bad += move_cards(repo, prs, s, dry)  # last: a broken board stops no merge
    return 1 if bad else 0


def origin():
    url = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", url)
    if not m: raise Refused("no GitHub origin here: pass --repo owner/name")
    return m[1]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["clear", "check", "why", "load", "add", "drop", "list", "tick", "report"])
    p.add_argument("pr", nargs="?", type=int); p.add_argument("sha", nargs="?")
    p.add_argument("--repo"); p.add_argument("--first", action="store_true"); p.add_argument("--dry-run", action="store_true"); p.add_argument("--review-again", action="store_true")
    p.add_argument("--operator-chose", metavar="WORDS", help="clear although the handoff check refuses")
    p.add_argument("--json", action="store_true")
    p.add_argument("--lanes", type=Path, help="optional JSON array of threadId, status and branch observations")
    p.add_argument("--installed", help="compare PR commit ancestry with this installed commit and origin HEAD")
    a = p.parse_args()
    if a.cmd != "report" and (a.json or a.lanes or a.installed): p.error("--json, --installed and --lanes require report")
    if a.cmd in ("clear", "check", "why", "add", "drop") and not a.pr: p.error("a PR number is needed")
    if a.cmd == "clear" and not re.fullmatch(r"[0-9a-f]{40}", a.sha or ""): p.error("the full 40-character SHA you read is needed")
    repo = a.repo or origin()
    if a.cmd == "report":
        try: lanes = json.loads(a.lanes.read_text("utf-8-sig")) if a.lanes else []
        except (OSError, ValueError) as e: p.error(str(e))
        if not isinstance(lanes, list) or not all(isinstance(t, dict) and all(isinstance(t.get(k), str) for k in ("threadId", "status")) and isinstance(t.get("branch") or "", str) for t in lanes):
            p.error("expected an array of threadId, status and optional branch")
        return report(repo, lanes, a.json, a.installed)
    if a.cmd == "clear": return clear(repo, a.pr, a.sha, a.review_again, a.operator_chose)
    if a.cmd == "check":
        bad = check(repo, one(repo, a.pr)); print(f"#{a.pr}: {bad or 'no'} faults"); return 1 if bad else 0
    if a.cmd == "why":
        pr = one(repo, a.pr); out = holds(repo, pr, s := settings(repo), me())
        if pr["state"] == "OPEN" and (h := base_hold(repo, pr, s)): out.append(h)
        print(f"#{a.pr}:", "; ".join(out) or "ready"); return 1 if out else 0
    if a.cmd == "tick": return tick(repo, a.dry_run)
    if a.cmd == "load":
        prs, who, s = every(repo), me(), settings(repo)
        with Queue() as q: line, after = q.data["queue"], q.data.get("not_before")
        print("\n".join(load(repo, prs, s, who, line, after) + board_lines(repo, prs, s))); return 0
    with Queue() as q:
        k, line = f"{repo}#{a.pr}", q.data["queue"]
        if k in line and (a.cmd == "drop" or a.first): line.remove(k)
        if a.cmd == "add" and k not in line: line.insert(0 if a.first else len(line), k)
        if a.cmd != "list": q.save()
        print("queue:", ", ".join(line) or "empty", "| not before:", q.data.get("not_before", "-"))


if __name__ == "__main__":
    try: sys.exit(main())
    except (Refused, RuntimeError, subprocess.TimeoutExpired) as e: print(f"{now():%Y-%m-%dT%H:%MZ} {e}", file=sys.stderr); sys.exit(1)
