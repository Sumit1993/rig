#!/usr/bin/env python3
"""Behaviour tests for merge-line.py. No network: the module's gh() is a fake; AI_CONTEXT_ROOT is a temp dir."""
import atexit, base64, contextlib, datetime as dt, importlib.util, io, json, os, re, shutil, sys, tempfile, time, unittest
from pathlib import Path
from unittest import mock
ROOT = Path(tempfile.mkdtemp()); atexit.register(shutil.rmtree, ROOT, True)
os.environ["AI_CONTEXT_ROOT"] = str(ROOT)
spec = importlib.util.spec_from_file_location("ml", os.environ.get("MERGE_LINE") or Path(__file__).resolve().parent.parent / "merge-line.py")
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
A, B = "a" * 40, "b" * 40
T = dt.datetime.now(dt.timezone.utc)
DIFF = "diff --git a/f b/f\nindex 111..222 100644\n--- a/f\n+++ b/f\n@@ -1,3 +1,3 @@ def one():\n keep\n-old\n+new\n"
CHANGED = DIFF + "+sneaky\n"
ASK = "@coderabbitai review"
S = {"auto_merge": True, "merge_method": "squash"}
def z(m=0): return (T + dt.timedelta(minutes=m)).isoformat().replace("+00:00", "Z")
def state(): return {"queue": []}
def note(body, m, who="coderabbitai"): return {"author": {"login": who}, "createdAt": z(m), "updatedAt": z(m), "body": body}
def review(m, body="ok", who="coderabbitai", of=None): return {"author": {"login": who}, "submittedAt": z(m), "body": body, "commit": {"oid": of} if of else None}
def index(old, new): return DIFF.replace("111..222", f"{old * 7}..{new * 7}")
def run(conclusion, name="CI", suite=None): return {"name": name, "conclusion": conclusion, "startedAt": z(-5), "checkSuite": {"conclusion": suite or conclusion}}
def legacy(st, context): return {"context": context, "state": st, "description": "", "createdAt": z(-5)}
def rollup(*c): return {"statusCheckRollup": {"contexts": {"nodes": list(c)}} if c else None}
def checks(*c): return nodes({"commit": rollup(*c)})
def status(desc, m=-30, st="SUCCESS", who="me"): return {"context": {"state": st, "description": desc, "createdAt": z(m), "creator": {"login": who}}}
def desc(n=1, diff=DIFF, again=False): return f"#{n} content {M.fingerprint(diff)}" + (", review again" if again else "")
def nodes(*x): return {"nodes": list(x)}
def commit(sha, st=None): return {"commit": {"oid": sha, "status": st}}
def pr(n=1, head=None, **kw):
    """A PR that may merge: reviewed, green, cleared at its head by `me`."""
    head = head or f"{n:x}" * 40
    return {"number": n, "title": f"t{n}", "state": "OPEN", "isDraft": False, "mergeStateStatus": "CLEAN", "headRefOid": head,
        "headRefName": f"feat/{n}", "baseRefName": "main", "changedFiles": 1, "additions": 1, "deletions": 1, "author": {"__typename": "User", "login": "me"},
        "autoMergeRequest": None, "labels": nodes(), "reviews": nodes(review(-60)), "reviewThreads": nodes(),
        "comments": nodes(), "checks": checks(run("SUCCESS")), "commits": nodes(commit(head, status(desc(n)))),
        "timelineItems": nodes(), **kw}
def fresh(n=1, **kw):
    """A PR nobody has reviewed or cleared."""
    p = pr(n, reviews=nodes(), **kw); p["commits"]["nodes"][0]["commit"]["status"] = None; return p
def labels(*l): return nodes(*({"name": x} for x in l))
def moved(n=1, **kw):
    """Cleared at A, now at another head."""
    head = f"{n:x}" * 40
    return pr(n, head, commits=nodes(commit(A, status(desc(n))), commit(head)), **kw)
def changed(name, status="modified", patch="@@\n-a\n+b", old=None, n=2):
    return {"filename": name, "previous_filename": old, "status": status, "additions": n, "deletions": 0, "changes": n, "patch": patch}
class Base(unittest.TestCase):
    def setUp(self):
        for p in ROOT.iterdir(): shutil.rmtree(p) if p.is_dir() else p.unlink()
        self.prs, self.diffs, self.writes, self.broken, self.history, self.reads = {}, {}, [], set(), [], []
        self.tips, self.folders, self.stalls, self.body, self.files, self.found, self.base = [], {}, 0, "", [changed("f")], {}, "0" * 40
        self.rules = [{"type": "required_status_checks", "parameters": {"required_status_checks": [{"context": c} for c in ("CI", "lint", "never")]}}]
        M.gh = self.gh; self.flow(**S)
    def flow(self, **kw): (ROOT / "r").mkdir(exist_ok=True); (ROOT / "r" / "flow.json").write_text(json.dumps(kw))
    def add(self, *prs):
        for p in prs: self.prs[p["number"]] = p
        return prs[0]
    def read(self, key, got):
        if key in self.broken: raise RuntimeError(f"{key} is unreadable")
        return got
    def graphql(self, text):
        if "qualifiedName" in text: return {"ref": {"target": {"history": nodes(*self.history)}}}
        if "pullRequests(" in text: return {"pullRequests": {"pageInfo": {"hasNextPage": False, "endCursor": None}, **nodes(*self.prs.values())}}
        n = int(re.search(r"\bn=(\d+)", text)[1])
        return {"pullRequest": self.read(("read", n), self.prs[n])}
    def gh(self, *a, stdin=None, timeout=60):
        text = " ".join(map(str, a))
        if "graphql" in a:
            if self.stalls: self.stalls -= 1; raise M.subprocess.TimeoutExpired("gh", timeout)
            return json.dumps({"data": {"repository": self.graphql(text)}})
        if a[:2] == ("api", "user"): return "me\n"
        if "rules/branches/" in text: return self.read("rules", json.dumps(self.rules))
        if m := re.search(r"repos/o/r/contents/(.+?)\?ref=(\S+)", text):
            self.reads.append(m[2]); there = self.folders[m[1]]
            if isinstance(there, Exception): raise there
            return json.dumps([{"name": n} for n in there])
        if m := re.search(r"compare/\S+?\.\.\.([0-9a-f]{40})", text): return self.read(m[1], self.diffs.get(m[1], DIFF))
        if "git/ref/heads/" in text: return self.tips.pop(0) if self.tips else "t"
        if m := re.fullmatch(r"api repos/o/r/pulls/(\d+)", text): p = self.prs[int(m[1])]; return json.dumps({"head": {"sha": p["headRefOid"]}, "base": {"ref": p["baseRefName"]}, "changed_files": p["changedFiles"]})
        if "/files" in text: return "\n".join(map(json.dumps, self.files))
        if re.search(r"repos/o/r/pulls/\d+$|pulls/\d+ --jq", text): return json.dumps({"body": self.body, "base": self.base})
        if m := re.search(r"repos/o/r/(?:commits/|actions/runs/|(?=git/blobs/))(\S+)", text):
            if m[1] not in self.found: raise RuntimeError("HTTP 404")
            return self.found[m[1]]
        self.writes.append(a)
        if "--disable-auto" in a: self.prs[int(a[2])]["autoMergeRequest"] = None
        elif "merge" in a: self.read(("merge", int(a[2])), "")
        if m := re.search(r"statuses/([0-9a-f]{40})", text):
            f = dict(x.split("=", 1) for x in a if "=" in x)
            for c in (c["commit"] for p in self.prs.values() for c in p["commits"]["nodes"]):
                if c["oid"] == m[1]: c["status"] = status(f["description"], 0, f["state"].upper())
        return ""
    def posted(self, sha):
        return [dict(x.split("=", 1) for x in a if "=" in x) for a in self.writes if any(str(x).endswith("statuses/" + sha) for x in a)]
    def merged(self): return [int(a[2]) for a in self.writes if "merge" in a and "--disable-auto" not in a]
    def asked(self): return [int(a[2]) for a in self.writes if "comment" in a]
    def holds(self, p, s=S): return M.holds("o/r", p, s, "me")
    def one(self, *prs, s=S, now=None, broken=()):
        """The PRs one pass merges. `now` is what GitHub says by the time it merges, when the list is stale."""
        self.writes.clear(); self.prs = {}; self.add(*(now or prs)); self.broken = set(broken)
        self.errors = M.merge_one("o/r", list(prs), s, "me", False); return self.merged()
class Fingerprint(Base):
    def test_a_position_is_nothing_and_content_everything(self):
        picture = "diff --git a/i b/i\nindex 111..222 100644\nBinary files a/i and b/i differ\n"
        for same, old, new in ((True, "-1,3 +1,3", "-40,3 +41,3"), (True, "111..222", "333..444"), (False, "+new", "+newer"), (False, " keep", " kept"),
                               (False, "+new", "+  new"), (False, "+new", "+new "), (False, "b/f", "b/g"), (False, "def one", "def two")):
            self.assertEqual(M.fingerprint(DIFF) == M.fingerprint(DIFF.replace(old, new)), same, new)
        for head in ("", DIFF): self.assertNotEqual(M.fingerprint(head + picture), M.fingerprint(head + picture.replace("222", "333")))
class Clear(Base):
    def test_b_writes_the_clearance_and_never_merges(self):
        for again in (False, True):
            self.writes.clear(); self.add(pr(1, A)); M.clear("o/r", 1, A, again)
            got = self.posted(A)[0]
            self.assertEqual((got["state"], got["context"], got["description"]), ("success", "rig/cleared", desc(1, again=again)))
            self.assertRegex(got["description"], r"^#1 content [0-9a-f]{40}"); self.assertEqual(len(self.writes), 1)
    def test_b_refuses_writing_nothing(self):
        for kw, sha, broke in (({}, B, False), ({"headRefName": "release-please--x"}, A, False),
                               ({"author": {"__typename": "Bot", "login": "d"}}, A, False), ({}, A, True)):
            self.add(pr(1, A, **kw)); self.broken = {A} if broke else set()
            self.assertRaises(M.Refused, M.clear, "o/r", 1, sha, False); self.assertEqual(self.writes, [])
class Clearance(Base):
    def test_c_only_by_who_and_for_this_pr(self):
        for n, who, st, want in ((1, "me", status(desc(1)), (A, M.fingerprint(DIFF), False)), (1, "me", status(desc(1, again=True)), (A, M.fingerprint(DIFF), True)),
                                 (1, "other", status(desc(1)), None), (2, "me", status(desc(1)), None), (1, "me", status(desc(1), st="FAILURE"), None)):
            got = M.clearance(pr(n, A, commits=nodes(commit(A, st))), who)
            self.assertEqual(got and (got["sha"], got["hash"], bool(got["again"])), want); self.assertTrue(not got or got["at"])
    def test_c_newest_wins_force_push_counts_and_a_new_base_ends_it(self):
        old, new = commit(B, status(desc(1, CHANGED), -60)), commit(A, status(desc(1), -10))
        for order in ([old, new], [new, old]): self.assertEqual(M.clearance(pr(1, A, commits=nodes(*order)), "me")["sha"], A)
        gone = pr(1, B, commits=nodes(commit(B)), timelineItems=nodes({"beforeCommit": commit(A, status(desc(1)))["commit"]}))
        self.assertEqual(M.clearance(gone, "me")["sha"], A); self.assertEqual(self.holds(gone), [])
        self.diffs[A] = CHANGED; self.assertTrue(self.holds(pr(1, A, baseRefName="other")))
class Holds(Base):
    def held(self, count, *cases, s=S):
        """`cases` say how each PR differs from one that may merge, `count` how many reasons hold it."""
        for kw in cases:
            with self.subTest(kw=kw, s=s): self.assertEqual(len(self.holds(pr(**kw), s)), count, self.holds(pr(**kw), s))
    def test_d_each_reason(self):
        self.held(1, {"state": "CLOSED"}, {"state": "MERGED"}, {"isDraft": True}, {"headRefName": "release-please--x"}, {"author": {"__typename": "Bot", "login": "b"}},
                  {"reviewThreads": nodes({"isResolved": False})}, {"commits": nodes(commit("1" * 40))},
                  *({"labels": labels(x)} for x in ("needs-operator", "blocked", "parked")), *({"mergeStateStatus": x} for x in ("BLOCKED", "BEHIND", "DIRTY", "UNKNOWN")),
                  *({"checks": checks(x)} for x in (run("FAILURE"), run("TIMED_OUT"), legacy("FAILURE", "ci/x"), legacy("ERROR", "ci/x"))),
                  *({"reviews": nodes(*x)} for x in ([], [review(-60, who="someone")], [review(-60), review(-10, '<img alt="Outside diff">')],
                                                   [review(-10, "Outside diff range comments (2)")])))
        for s in ({}, {"auto_merge": False}, {"auto_merge": "true"}, {"auto_merge": True, "merge_method": "octopus"}): self.held(1, {}, s=s)
        self.assertGreaterEqual(len(self.holds(pr(isDraft=True, labels=labels("blocked"), checks=checks(run("FAILURE"))))), 3)
    def test_d_changed_or_unreadable(self):
        p = moved(); self.diffs[p["headRefOid"]] = CHANGED; self.assertTrue(self.holds(p))
        self.broken.add(p["headRefOid"]); self.assertTrue(self.holds(p))
    def test_d_what_holds_nothing(self):
        self.held(0, *({"mergeStateStatus": x} for x in ("CLEAN", "UNSTABLE", "HAS_HOOKS"))); self.assertEqual(self.holds(moved()), [])
        self.held(0, {"labels": labels("coderabbit_skip"), "reviews": nodes()}, {"reviews": nodes(), "comments": nodes(note("No actionable comments were generated", -40))},
                  {"checks": checks(legacy("FAILURE", "rig/cleared"), legacy("ERROR", "CodeRabbit"))}, {"checks": checks(legacy("PENDING", "ci/x"), run(None))},
                  {"reviewThreads": nodes({"isResolved": True})}, {"reviews": nodes(review(-60, "Outside diff range comments (2)"))})
        red = {"checks": checks(run("FAILURE", "pr-state"), legacy("FAILURE", "pr-state/x"))}
        self.held(0, red, s={**S, "ignore_checks": "^pr-state"}); self.held(1, red, s={**S, "ignore_checks": "^lint"})
    def test_d_skip_label_stops_counting_above_the_limit(self):
        for add, delete, seen, over, held in ((60, 41, nodes(), 100, True), (60, 40, nodes(), 100, False), (60, 41, nodes(review(-60)), 100, False),
                                              (9000, 9000, nodes(), 0, False), (9000, 9000, nodes(), None, False)):
            got = self.holds(pr(labels=labels("coderabbit_skip"), additions=add, deletions=delete, reviews=seen), {**S, "review_over": over})
            self.assertEqual(["coderabbit_skip" in x for x in got], [True] * held, (add, delete, over))
    def test_d_a_cancelled_run_counts_until_a_newer_one_has_the_check(self):
        old, new = run("FAILURE", suite="CANCELLED"), {**run("SUCCESS"), "startedAt": z(-1)}
        for held, *c in ((False, old, new), (True, old), (True, old, {**new, "name": "other"}), (True, old, {**new, "conclusion": "FAILURE"}), (True, run("FAILURE"), new)):  # the last passed only on a rerun
            self.assertEqual(bool(self.holds(pr(checks=checks(*c)))), held, c)
    def test_d_review_again_needs_a_review_of_that_commit_or_later(self):
        old, later = "c" * 40, "1" * 40; said = "No actionable comments. Reviewing files between " + B + " and "
        line = nodes(commit(old), commit(A, status(desc(1, again=True))), commit(later))
        for held, of, text in ((False, A, None), (False, later, None), (True, old, None), (False, None, said + A + "."), (False, None, said + later + "."),
                               (True, None, said + old + "."), (True, None, "No actionable comments")):
            got = self.holds(pr(1, later, commits=line, reviews=nodes(*[review(-10, of=of)] * bool(of)), comments=nodes(*[note(text, -10)] * bool(text))))
            self.assertEqual(bool(got), held, (of, text))
class Moved(Base):  # cleared at A, now at 1111
    def case(self, was, now):
        p = moved(); self.diffs = {A: was, p["headRefOid"]: now}; self.broken = set(); return p
    def test_4_untouched_base_needs_the_same_blob(self):
        f, g = index, lambda old, new: index(old, new).replace("/f", "/g")
        for held, was, now in ((True, f("1", "2"), f("1", "3")), (False, f("1", "2"), f("1", "2")), (False, f("1", "2"), f("4", "5")),  # base merged in, same file touched
                               (True, f("1", "2") + g("8", "9"), f("4", "5") + g("8", "0"))):
            self.assertEqual(bool(self.holds(self.case(was, now))), held, (was, now))
    def test_4_unreadable_cleared_diff_holds_without_failing(self):
        p = self.case(DIFF, DIFF); self.broken = {A}; self.add(p)
        self.assertIn("could not be read", " ".join(self.holds(p)))
        M.flag_changed("o/r", [p], S, "me", False); self.assertEqual(self.writes, [])
class Merge(Base):
    def test_e_merges_one_p0_first_then_lowest(self):
        self.assertEqual(self.one(pr(3), pr(1), pr(2)), [1]); self.assertEqual(self.one(pr(1), pr(3, labels=labels("p0")), pr(2)), [3])
        self.assertEqual(self.one(pr(1, isDraft=True), pr(2)), [2]); self.assertEqual(self.one(pr(1, isDraft=True)), [])
        for s in ({}, {"auto_merge": False}): self.assertEqual(self.one(pr(1), s=s), [])
    def test_e_method_head_and_subject(self):
        for method in ("merge", "squash", "rebase"):
            self.one(pr(1, A), s={"auto_merge": True, "merge_method": method})
            self.assertEqual([list(a) for a in self.writes], [["pr", "merge", "1", "-R", "o/r", "--" + method, "--match-head-commit", A, "--subject", "t1 (#1)"]])
    def test_e_a_stack_merges_from_the_bottom_and_waits_for_the_result(self):
        stack = {"stack": {"baseRefName": "main"}}
        self.assertEqual(self.one(pr(2, baseRefName="feat/1", stackEntry=stack)), [])
        self.add(pr(1, A, stackEntry=stack)); answers, fake = [], self.gh
        M.gh = lambda *a, **kw: json.dumps({"status": answers.pop(0), "details": {"uuid": "u", "message": "no"}}) if any("merge-async" in x for x in a) else fake(*a, **kw)
        for got, errors, told in ((["pending", "merged"], 0, "#1 merged"), (["pending"] * 21, 0, "not merged yet"), (["failed"], 1, "did not merge")):
            answers[:] = got
            with mock.patch.object(M.time, "sleep"), contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(M.merge_one("o/r", [self.prs[1]], S, "me", False), errors)
            self.assertIn(told, out.getvalue()); self.assertEqual((answers, self.writes), ([], []))
    def test_2_base_hold(self):
        ok, bad, cancelled = rollup(run("SUCCESS")), rollup(run("FAILURE")), rollup(run("FAILURE", suite="CANCELLED"))
        lint = lambda c, **kw: run(c, "lint", **kw)
        for held, history in ((False, []), (True, [bad, ok]), (False, [ok, bad]), (True, [rollup(run(None)), bad]), (True, [rollup(), bad]),
                              (False, [cancelled, ok]), (True, [cancelled, bad]), (False, [cancelled]), (False, [rollup(run("FAILURE", "optional"))]),
                              (True, [rollup(legacy("FAILURE", "CI"))]), (True, [rollup(run("SUCCESS"), lint(None)), rollup(lint("FAILURE"))]),
                              (True, [rollup(run("SUCCESS"), lint("FAILURE", suite="CANCELLED")), rollup(lint("FAILURE"))]),
                              (False, [rollup(run("SUCCESS")), rollup(run("FAILURE"), lint("SUCCESS"))])):
            self.history = history; got = M.base_hold("o/r", pr(), S)
            self.assertEqual(bool(got), held, history); self.assertIsInstance(got, str)
            self.assertEqual(M.base_hold("o/r", pr(labels=labels("p0")), S), "")
    def test_2_merge_queue_holds_every_pr(self):
        self.rules.append({"type": "merge_queue", "parameters": {}})
        for p in (pr(), pr(labels=labels("p0"))): self.assertTrue(M.base_hold("o/r", p, S))
        self.assertEqual(self.one(pr(1, labels=labels("p0"))), [])
    def test_3_rereads_before_merging(self):
        for kw in ({"labels": labels("blocked")}, {"isDraft": True}, {"mergeStateStatus": "BLOCKED"}):
            self.one(pr(1), now=[pr(1, **kw)]); self.assertEqual(self.writes, [], kw)
        pushed = moved(); self.diffs[pushed["headRefOid"]] = CHANGED; self.assertEqual(self.one(pr(1, A), now=[pushed]), [])
        self.diffs = {}; self.assertEqual(self.one(pr(1, A), now=[moved()]), [1]); self.assertIn("1" * 40, self.writes[0])
    def test_3_a_failure_lets_the_next_go(self):
        for broken, errors, merged in ((), 0, [1]), ([("merge", 1)], 1, [1, 2]), ([("read", 1)], 1, [2]):
            self.assertEqual((self.one(pr(1), pr(2), pr(3), broken=broken), self.errors), (merged, errors))
    def test_e_unreadable_base_merges_nothing_but_still_asks(self):
        self.add(pr(1), fresh(2)); self.broken.add("rules")
        self.assertEqual(M.tick("o/r", False), 1); self.assertEqual((self.merged(), self.asked()), ([], [2]))
class Flag(Base):
    def flag(self, dry=False, s=S): return M.flag_changed("o/r", list(self.prs.values()), s, "me", dry)
    def test_f_flags_changed_content_once(self):
        p = self.add(moved()); self.diffs[p["headRefOid"]] = CHANGED
        self.assertFalse(self.flag()); self.assertFalse(self.flag())
        self.assertEqual([x["state"] for x in self.posted(p["headRefOid"])], ["failure"]); self.assertEqual(len(self.writes), 1)
    def test_1_consent_turns_every_auto_merge_off(self):
        armed = {"autoMergeRequest": {"enabledAt": z()}}
        for s, dry, off in ((S, False, [1, 2, 3]), ({}, False, []), ({"auto_merge": False}, False, []), (S, True, [])):
            self.writes.clear(); self.prs = {}; p = moved(3, **armed); self.diffs[p["headRefOid"]] = CHANGED
            self.add(fresh(1, **armed), pr(2, **armed), p, pr(4, headRefName="release-please--x", **armed),
                     pr(5, author={"__typename": "Bot", "login": "b"}, **armed), fresh(6))
            self.flag(dry, s); self.assertEqual((sorted(int(a[2]) for a in self.writes if "--disable-auto" in a), len(self.posted("3" * 40))), (off, 0 if dry else 1), s)
        self.assertEqual(self.writes, [])  # the last was a dry run
def new_file(path):
    return f"diff --git a/{path} b/{path}\nnew file mode 100644\nindex 0000000..abc1234\n--- /dev/null\n+++ b/{path}\n@@ -0,0 +1 @@\n+x\n"
ORDER = {**S, "ordered_paths": ["db/migrations", "seeds"]}
class Order(Base):
    def setUp(self):
        super().setUp(); self.folders = {"db/migrations": ["0004_d", "meta", "0002_b"], "seeds": []}
    def adds(self, *paths, n=1, **kw):
        """A cleared, reviewed PR whose diff adds these files."""
        diff = "".join(map(new_file, paths)); p = pr(n, **kw); self.diffs[p["headRefOid"]] = diff
        p["commits"]["nodes"][0]["commit"]["status"] = status(desc(n, diff)); return p
    def held(self, p, s=ORDER): got = M.order_hold("o/r", p, s); self.assertIsInstance(got, str); return bool(got)
    def test_entry_must_sort_after_the_newest_on_the_base(self):
        for want, path in ((True, "0003_x.sql"), (True, "0004_x.sql"), (False, "0005_x.sql"), (True, "0003_x/migration.sql"),
                           (False, "0005_x/migration.sql"), (False, "0002_b/extra.sql"), (False, "notes.sql"), (False, ".gitkeep"), (False, "archive/0001_x.sql")):
            self.assertEqual(self.held(self.adds("db/migrations/" + path)), want, path)
        self.assertIn("main", self.reads)  # the base as it is now
    def test_missing_folder_holds_nothing_and_what_cannot_be_read_does(self):
        p = self.adds("db/migrations/0001_x.sql")
        self.folders["db/migrations"] = RuntimeError("gh: Not Found (HTTP 404)"); self.assertFalse(self.held(p))
        for said in ("gh: Server Error (HTTP 500)", "gh: rate limit exceeded (HTTP 403)"):
            self.folders["db/migrations"] = RuntimeError(said); self.assertRaises(RuntimeError, M.order_hold, "o/r", p, ORDER)
        p = self.adds("db/migrations/0005_x.sql"); self.broken = {p["headRefOid"]}; self.assertTrue(self.held(p))
    def test_a_pr_too_large_to_diff_is_ordered_by_its_whole_file_list_and_cleared_for_one_commit(self):
        moves, p = [changed(f"apps/{i}.ts", "renamed", old=f"src/{i}.ts") for i in range(2385)], self.add(pr(1, A, changedFiles=2385))
        self.files = moves; M.clear("o/r", 1, A, False); self.assertEqual((self.posted(A)[0]["description"], self.holds(p, ORDER), self.held(p)), ("#1 content unhashed", [], False))
        for status in ("added", "copied", "renamed"):
            self.files = [*moves[1:], changed("db/migrations/0003_x.sql", status)]; self.assertIn("0003_x.sql sorts before", M.order_hold("o/r", p, ORDER), status)
        for bad in (moves[1:], [*moves[1:], moves[1]], [*moves[1:], changed("x", "odd")]): self.files = bad; self.assertIn("could not be trusted", M.order_hold("o/r", p, ORDER))
        self.files, self.tips = moves, ["t", "u"]; self.assertIn("moved while", M.order_hold("o/r", p, ORDER)); p["changedFiles"] = 3001; self.assertIn("3000 files at most", M.order_hold("o/r", p, ORDER)); p["changedFiles"], p["headRefOid"] = 300, B; p["commits"]["nodes"].append(commit(B)); self.assertEqual(self.holds(p), ["changed since it was cleared"])
        self.assertIn("not reviewed yet, and too large for coderabbit_skip", self.holds(fresh(1, changedFiles=2385, labels=labels(M.SKIP), additions=999), {**ORDER, "review_over": 500}))
    def test_merge_stops_when_the_base_moved_and_the_next_goes(self):
        prs = [self.adds("db/migrations/0005_x.sql"), pr(2)]; self.assertEqual(self.one(*prs, s=ORDER), [1])
        self.folders["db/migrations"].append("0006_f"); self.assertEqual(self.one(*prs, s=ORDER), [2])
class Reviews(Base):
    def next(self, s, m, *prs, **kw): return M.next_review("o/r", list(prs), s, M.ts(z(m)), **kw)[0]
    def test_g_discovers_only_reviewable(self):
        for p in (pr(), fresh(labels=labels("coderabbit_skip")), fresh(isDraft=True), fresh(headRefName="release-please--x"),
                  fresh(author={"__typename": "Bot", "login": "b"}), fresh(comments=nodes(note(ASK, -30, "me"))),
                  fresh(comments=nodes(note(ASK, -200, "me"), note(ASK, -90, "me")))):
            with self.subTest(p=p): self.assertIsNone(self.next(state(), 0, p))
        s = state(); self.next(s, 0, fresh(isDraft=True)); self.assertEqual(self.next(s, 1, fresh(2), fresh()), 2)  # a draft takes no place
        n, log = M.next_review("o/r", [fresh()], state(), T); self.assertEqual((n, type(log)), (1, list))
    def test_g_blocked_or_parked_is_not_asked_needs_operator_is(self):
        for label, asked in (("blocked", 2), ("parked", 2), ("needs-operator", 1)):
            with self.subTest(label=label):
                s = {"queue": ["o/r#1", "o/r#2"]}
                self.assertEqual(self.next(s, 0, fresh(labels=labels(label)), fresh(2)), asked)
                if asked == 2: self.assertEqual(self.next(s, 40, fresh(), pr(2)), 1)  # label gone
    def test_g_ten_minutes_after_any_request(self):
        other = pr(2, comments=nodes(note(ASK, -9, "me")), reviews=nodes(review(-8)))
        s = state(); self.assertIsNone(self.next(s, 0, fresh(), other)); self.assertEqual(self.next(s, 2, fresh(), other), 1)
    def test_g_unanswered_asked_once_more_after_an_hour(self):
        s, p = state(), fresh(); self.assertEqual(self.next(s, 0, p), 1); p["comments"]["nodes"].append(note(ASK, 0, "me"))
        self.assertIsNone(self.next(s, 59, p)); self.assertEqual(self.next(s, 61, p), 1); p["comments"]["nodes"].append(note(ASK, 61, "me"))
        for m in (125, 200, 500): self.assertIsNone(self.next(s, m, p))
    def test_g_rate_limit_requeues_in_front_and_waits(self):
        s, p = state(), fresh(); self.assertEqual(self.next(s, 0, p, fresh(2)), 1)
        p["comments"]["nodes"] += [note(ASK, 0, "me"), note("Review rate limited. Try again in 12 minutes and 5 seconds.", 11)]
        self.assertEqual([self.next(s, m, p, fresh(2)) for m in (11, 23, 25)], [None, None, 1])
class Tick(Base):
    def test_a_stalled_read_is_tried_again(self):
        self.add(pr(1)); self.stalls = 2; self.assertEqual(M.tick("o/r", False), 0); self.assertEqual(self.merged(), [1])
        self.stalls = 9; self.assertRaises(RuntimeError, M.tick, "o/r", False)
    def test_tick_merges_flags_and_asks_once(self):
        self.flow(**S, ignore_checks="^pr-state"); p = moved(3); self.diffs[p["headRefOid"]] = CHANGED
        self.add(pr(1, checks=checks(run("FAILURE", "pr-state"))), fresh(2), p)
        self.assertEqual(M.tick("o/r", False), 0)
        self.assertEqual((self.merged(), self.asked(), [x["state"] for x in self.posted("3" * 40)]), ([1], [2], ["failure"]))
        self.assertIn(("pr", "comment", "2", "-R", "o/r", "--body", ASK), self.writes); self.assertTrue(M.STATE.exists())
        del self.prs[1]; self.writes.clear(); M.tick("o/r", False); self.assertEqual(self.writes, [])
    def test_h_dry_run_writes_nothing(self):
        p = moved(3, autoMergeRequest={"enabledAt": z()}); self.diffs[p["headRefOid"]] = CHANGED; self.add(pr(1), fresh(2), p)
        M.tick("o/r", True); self.assertEqual(self.writes, []); self.assertFalse(M.STATE.exists())
        M.STATE.parent.mkdir(parents=True, exist_ok=True); M.STATE.write_text('{"queue": []}'); M.tick("o/r", True)
        self.assertEqual((self.writes, M.STATE.read_text()), ([], '{"queue": []}'))
    def test_h_bad_queue_is_refused_not_reset(self):
        M.STATE.parent.mkdir(parents=True); self.add(fresh())
        for text in ("{half", "{}"):
            M.STATE.write_text(text)
            self.assertRaises(M.Refused, M.tick, "o/r", False); self.assertEqual(M.STATE.read_text(), text); self.assertEqual(self.asked(), [])
class LimitedTypes(Base):
    def test_mixed_line_and_the_other_lines_keep_every_pr(self):
        prs = [pr(1, title="feat: a"), fresh(2, title="fix: b"), pr(3, title="untyped"), fresh(4, title="docs: d")]
        out = M.load("o/r", prs, {**S, "limited_types": ["feat", "refactor", "perf"], "ready_prs": 5}, "me", [])
        for line in ("ready: 2 (#1, #3) of 5 places", "ready, no limit: 2 (#2, #4)", "ready but not cleared: 2 (#2, #4)"): self.assertIn(line, out)
def card(i, status="In Progress", *prs, ticked=0, criteria=0):
    return {"id": i, "title": i, "status": status, "references": [f"https://github.com/o/r/pull/{n}" for n in prs], "openQuestionCount": 0,
        "acceptanceCriteriaCompleted": ticked, "acceptanceCriteriaCount": criteria, "updatedAt": z(), "createdAt": z()}
PLAN = {**S, "plan": "plan-dir"}
class Cards(Base):
    def setUp(self):
        super().setUp(); self.cards, self.edits, self.gone, self.asked_states, self.before, self.failing = [], [], {}, [], [], False
        M.board, M.pr_states = self.board, self.pr_states
    def board(self, plan, *a):
        self.assertEqual(plan, "plan-dir"); self.before.append(len(self.writes))
        if a[:3] == ("task", "list", "--json"):
            if self.failing: raise RuntimeError("backlog failed")
            return json.dumps({"tasks": [c for c in self.cards if (c["status"] == "Done") == ("--status" in a)]})
        self.assertEqual((a[:2], a[3], len(a)), (("task", "edit"), "-s", 5)); self.edits.append((a[2], a[4]))
        next(c for c in self.cards if c["id"] == a[2])["status"] = a[4]; return ""
    def pr_states(self, repo, numbers):
        self.assertEqual(repo, "o/r"); self.asked_states.append(sorted(numbers)); return {n: self.gone[n] for n in numbers if n in self.gone}
    def tick(self):
        with contextlib.redirect_stdout(io.StringIO()): return M.tick("o/r", False)
    def move(self, cards, prs=(), gone=None):
        self.cards, self.gone = cards, gone or {}; self.edits.clear(); self.asked_states.clear()
        self.assertEqual(M.move_cards("o/r", list(prs), PLAN, False), 0); return dict(self.edits)
    def test_report_keeps_candidates_out_of_delivery(self):
        a = dict(card("A"), references=["branch:work@bbbbbbbb", "t3-thread://v2/host/thread:x"], dependencies=["B"])
        b = dict(card("B", "Done", 7), references=["https://github.com/o/r/pull/7", "branch:local@aaaaaaaa"])
        rows = [a, b, dict(card("C", "To Do", 7), parentTaskId="D"), dict(card("D"), labels=["paused"]), dict(card("E", "To Do"), dependencies=["B","D"])]
        prs = [dict(pr(7), headRepository={"nameWithOwner":"o/r"}, headRefName="work", headRefOid=A), dict(pr(8), headRepository={"nameWithOwner":"fork/r"}, headRefName="work", headRefOid=A)]
        r = M.reconcile("o/r", rows, prs, {"work":A,"local":A}, {"work":A}, [{"threadId":"thread:x","status":"completed"}])
        self.assertEqual(r["cards"]["A"]["candidates"], [7])
        self.assertEqual(r["cards"]["A"]["references"], [])
        self.assertIn("stale pin: work", r["cards"]["A"]["issues"])
        self.assertIn("completed lane without handoff evidence", r["cards"]["A"]["issues"])
        self.assertEqual(r["staged"], {"B":["local"]})
        self.assertEqual(r["shared"], {"7":["B","C"]})
        self.assertEqual((r["cards"]["C"]["holds"], r["prepared"]), (["D"], {"E":["B"]}))
        self.assertEqual((self.edits, self.writes, a["status"]), ([], [], "In Progress"))
    def test_open_pr(self):
        for why, status, refs, prs, gone, want in (
                ("out of draft", "To Do", (7,), [pr(7)], {}, "In Review"),
                ("all drafts", "To Do", (7, 8), [pr(7, isDraft=True), pr(8, isDraft=True)], {}, None),
                ("one of two out of draft", "In Progress", (7, 8), [pr(7, isDraft=True), pr(8)], {}, "In Review"),
                ("one merged, one open", "In Progress", (7, 8), [pr(8)], {7: "MERGED"}, "In Review"),
                ("one merged, one draft", "In Progress", (7, 8), [pr(8, isDraft=True)], {7: "MERGED"}, None),
                ("already there", "In Review", (7,), [pr(7)], {}, None)):
            with self.subTest(why): self.assertEqual(self.move([card("PL-1", status, *refs)], prs, gone), {"PL-1": want} if want else {})
    def test_merged_and_every_criterion_ticked_is_done(self):
        cards = [card("PL-1", "In Review", 7), card("PL-2", "In Progress", 8, ticked=2, criteria=2), card("PL-3", "To Do", 7, 9)]
        self.assertEqual(self.move(cards, gone={7: "MERGED", 8: "MERGED", 9: "CLOSED"}), {"PL-1": "Done", "PL-2": "Done", "PL-3": "Done"})
        self.assertEqual(self.asked_states, [[7, 8, 9]])
    def test_load_names_a_done_card_with_an_open_pr(self):
        self.cards = [card("PL-1", "Done", 7), card("PL-2", "Done", 8), card("PL-3", "In Review", 7), {**card("PL-4", "To Do"), "openQuestionCount": 1, "updatedAt": z(-50000)}]
        self.gone = {8: "MERGED"}; out = M.board_lines("o/r", [pr(7, isDraft=True)], PLAN); self.assertIn("done, but a PR is still open: 1 (PL-1)", out)
        self.assertIn("untouched for 30 days, to review: 1 (PL-4)", out); self.assertNotIn("archive", " ".join(out))
        self.failing = True; self.assertEqual(len(M.board_lines("o/r", [], PLAN)), 1)
    def test_tick_moves_cards_last_and_a_broken_board_stops_nothing(self):
        self.flow(**PLAN); self.add(pr(1), fresh(2)); self.cards = [card("PL-1", "To Do", 2)]
        self.assertEqual((self.tick(), self.edits), (0, [("PL-1", "In Review")])); self.assertEqual(self.before[0], 2)
        M.STATE.unlink(); self.writes.clear(); self.before.clear(); self.failing = True
        self.assertEqual((self.tick(), self.merged(), self.asked(), self.before), (1, [1], [2], [2]))
def imports(a, b): return f"@@ -1 +1 @@\n-import {{ x }} from \"{a}\";\n+import {{ x }} from \"{b}\";"
def shifted(name, old, new): return changed(f"{new}/{name}", "renamed", None, f"{old}/{name}", 0)
MOVE = [shifted("pay.service.ts", "lib/old", "lib/new"), shifted("tax.ts", "lib/old", "lib/new"),
        changed("app/a.ts", patch=imports("../lib/old/pay.service", "../lib/new/pay.service"))]
SCOPE = "## Scope\n- move: `lib/new/**`\n- paths: `app/**`\n"
BLOB, RUN = "https://github.com/o/r/blob/", "https://github.com/o/r/actions/runs/"
class Handoff(Base):
    def account(self, want, body, files, title="refactor: move", head=A, count=None, session="good-0001", part=0, before=()):
        """What `check` refuses (part 0) or notes (part 1) names `want`; None is nothing at all."""
        self.body, self.files = body, files; p = self.add(pr(1, head, title=title, changedFiles=count or len(files), commits=nodes(*map(commit, [*before, head]))))
        got = M.handoff.check(self.gh, "o/r", p, ROOT, session)[part]
        self.assertIn(want, " ".join(got)) if want else self.assertEqual(got, [])
    def test_a_move_accounts_for_every_change(self):
        feature, other = changed("app/export.ts", "added"), changed("app/b.ts")
        for want, body, files, title in ((None, SCOPE, MOVE, "refactor: x"), ("no `## Scope`", "", MOVE, "chore: x"), (None, "", MOVE[2:], "fix: x"),
                (None, SCOPE + "- new: `app/export.ts`, because the operator asked for export", [*MOVE, feature], "refactor: x"),
                ("no `## Scope`", "", [MOVE[0], feature], "chore: move panels"), ("no `## Scope`", "", [MOVE[0], feature, other], "chore: tidy"),
                (None, "", [MOVE[0], MOVE[2]], "chore: move panels"), (None, "", [MOVE[0], feature], "feat: export"), (None, "", [feature, other], "chore: move on"),
                ("Name a folder", SCOPE + "- edit: `**`, because all", [*MOVE, other], "refactor: x"),
                ("Say why", SCOPE + "- edit: `app/b.ts`", [*MOVE, other], "refactor: x")):
            with self.subTest(body=body, title=title): self.account(want, body, files, title)
        self.account("INSPECT: 1", SCOPE, [shifted("pay.tsx", "lib", "src/routes")], part=1)
        for bad in (imports("../lib/old/pay.service", "../lib/new/tax"), imports("https://x/old/a", "https://x/new/a"), "@@\n-a();\n-b();\n+b();\n+a();",
                    '@@\n-const u = "/api/old/pay";\n+const u = "/api/new/pay";', '@@\n-import "./a";\n import "./b";\n+import "./a";'):
            with self.subTest(bad=bad): self.account("Not in `## Scope`: edit app/b.ts", SCOPE, [*MOVE, changed("app/b.ts", patch=bad)])
        self.account("new app/export.ts", SCOPE, [*MOVE, feature])
        self.assertRaises(M.Refused, M.clear, "o/r", 1, A, False); self.assertEqual(self.writes, [])
        M.clear("o/r", 1, A, False, chose="ship it"); self.assertEqual(len(self.writes), 1)
    def test_a_list_github_cut_short_comes_from_git(self):
        self.account("git fetch", SCOPE, MOVE, count=3747)
        folder = self.enterContext(tempfile.TemporaryDirectory()); self.addCleanup(os.chdir, os.getcwd()); os.chdir(folder)
        def git(*a): return M.subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false", *a], check=True, capture_output=True, text=True).stdout.strip()
        def save(name, text):
            Path(name).write_text(text); git("add", "."); git("commit", "-qm", name); return git("rev-parse", "HEAD")
        git("init", "-q"); os.makedirs("lib/old"); os.mkdir("app")
        for i in range(3100): Path(f"lib/old/f{i}.ts").write_text(f"export const v{i} = {i};\n")
        self.base = save("app/a.ts", 'import { v1 } from "../lib/old/f1";\nrun(v1);\n'); os.rename("lib/old", "lib/new")
        clean, mixed = save("app/a.ts", 'import { v1 } from "../lib/new/f1";\nrun(v1);\n'), save("app/export.ts", "x\n")
        for want, head, count in ((None, clean, 3101), ("Not in `## Scope`: new app/export.ts (+1 -0)", mixed, 3102), ("Git here counts 3101", clean, 3102)):
            with self.subTest(want=want): self.account(want, SCOPE, MOVE, head=head, count=count)
    def test_ui_evidence_is_real_current_and_built_with_the_skills(self):
        ui, home, C, D = [changed("web/a.tsx")], ROOT / "home", "c" * 40, "d" * 40
        def claude(name, **given): return {"message": {"content": [{"type": "tool_use", "name": name, "input": given}]}}
        def codex(name, text): return {"payload": {"type": "custom_tool_call", "name": name, "input": text}}
        load, write = claude("Skill", skill="frontend"), claude("Edit", file_path="C:\\w\\web\\a.tsx")
        for path, *rows in ((".claude/projects/p/good-0001", load, write), (".claude/projects/p/late-0001", write, load), (".claude/projects/p/idle-0001", load),
                (".codex/sessions/rollout-1-codex-01", codex("exec", "cat web/a.tsx 2>/dev/null; cat frontend/SKILL.md"), codex("apply_patch", "*** Update File: web\\a.tsx")),
                (".codex/sessions/rollout-1-codex-02", codex("apply_patch", "*** Update File: web\\a.tsx"))):
            log = home / f"{path}.jsonl"; log.parent.mkdir(parents=True, exist_ok=True); log.write_text("\n".join(map(json.dumps, rows)))
        made = {A: ("2", {"README.md": "s4", "fake.png": "s5"}), C: ("3", {"a.png": "s1", "b.png": "s1", "README.md": "s2"}), D: ("1", {"old.png": "s3"})}
        self.found = {"7": A + " success", "8": B + " success", **{sha: json.dumps({"at": at, "files": files}) for sha, (at, files) in made.items()}}
        self.found.update({f"git/blobs/{x}": base64.b64encode(b"\x89PNG\r\n\x1a\n" if x != "s5" else b"# words").decode() for x in ("s1", "s3", "s5")})
        gate = f"## Frontend gate\nran on {A[:9]}\n"; shot = f"{gate}{BLOB}{C}/a.png"; other = "e" * 40
        self.enterContext(mock.patch.object(M.handoff, "HOME", home))
        self.enterContext(mock.patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "", "CODEX_THREAD_ID": ""}))
        for want, body in (('no "Frontend gate"', ""), ("no picture that", gate + "https://example.com/x.png"), ("does not exist", f"{gate}{BLOB}{other}/c.png"),
                ("Pin this link", f"{gate}{BLOB}main/README.md"), ("no picture that", f"{gate}{BLOB}{A}/README.md"), ("is not a picture", f"{gate}{BLOB}{A}/fake.png"), ("not made for this", f"{gate}{BLOB}{D}/old.png"),
                ("not made for this", f"{gate}{BLOB}{C}/z.png"), ("the same file", f"{shot} {BLOB}{C}/b.png"), ("no picture that", gate + RUN + "7"),
                ("Run 8", gate + RUN + "8"), ("names no commit", shot.replace(A[:9], B[:9]))):
            with self.subTest(want=want): self.account(want, body, ui, "feat: x", session=None)
        for want, session in (("No session log", None), ("No session log", "fake-0001"), ("No session log", "idle-0001"), (None, "codex-01"), (None, "good-0001"), (None, None),
                ("No session log", "fake-0001"), ("Session codex-02", "codex-02"), ("Session late-0001", "late-0001"), ("Session codex-02", "good-0001")):
            self.account(want, shot, ui, "feat: x", session=session)  # each lane's own check is remembered, and one good lane hides no late one
        self.diffs[B] = "web/a.tsx"; self.account("changed after that", shot, ui, "feat: x", head=B, before=[A])
        self.account(None, "", ui, "fix: a word")

if __name__ == "__main__":
    with contextlib.redirect_stdout(io.StringIO()): unittest.main()
