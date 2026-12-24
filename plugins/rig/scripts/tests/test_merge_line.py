#!/usr/bin/env python3
"""Behaviour tests for merge-line.py. No network: the module's gh() is a fake; AI_CONTEXT_ROOT is a temp dir."""
import atexit, contextlib, datetime as dt, importlib.util, io, json, os, re, shutil, sys, tempfile, time, unittest
from pathlib import Path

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
def at(m): return T + dt.timedelta(minutes=m)
def state(): return {"queue": []}
def note(body, m, who="coderabbitai"): return {"author": {"login": who}, "createdAt": z(m), "updatedAt": z(m), "body": body}
def review(m, body="ok", who="coderabbitai", of=None): return {"author": {"login": who}, "submittedAt": z(m), "body": body, "commit": {"oid": of} if of else None}
def index(old, new): return DIFF.replace("111..222", f"{old * 7}..{new * 7}")
def run(conclusion, name="CI", suite=None): return {"name": name, "conclusion": conclusion, "startedAt": z(-5), "checkSuite": {"conclusion": suite or conclusion}}
def legacy(st, context): return {"context": context, "state": st, "description": "", "createdAt": z(-5)}
def rollup(*c): return {"statusCheckRollup": {"contexts": {"nodes": list(c)}} if c else None}
def checks(*c): return {"nodes": [{"commit": rollup(*c)}]}
def status(desc, m=-30, st="SUCCESS", who="me"): return {"context": {"state": st, "description": desc, "createdAt": z(m), "creator": {"login": who}}}
def desc(n=1, diff=DIFF, again=False): return f"#{n} content {M.fingerprint(diff)}" + (", review again" if again else "")
def commit(sha, st=None): return {"commit": {"oid": sha, "status": st}}
def pr(n=1, head=None, **kw):
    """A PR that may merge: reviewed, green, cleared at its head by `me`."""
    head = head or f"{n:x}" * 40
    return {"number": n, "title": f"t{n}", "state": "OPEN", "isDraft": False, "mergeStateStatus": "CLEAN", "headRefOid": head,
        "headRefName": f"feat/{n}", "baseRefName": "main", "changedFiles": 1, "additions": 1, "deletions": 1, "author": {"__typename": "User", "login": "me"},
        "autoMergeRequest": None, "labels": {"nodes": []}, "reviews": {"nodes": [review(-60)]}, "reviewThreads": {"nodes": []},
        "comments": {"nodes": []}, "checks": checks(run("SUCCESS")), "commits": {"nodes": [commit(head, status(desc(n)))]},
        "timelineItems": {"nodes": []}, **kw}
def fresh(n=1, **kw):
    """A PR nobody has reviewed or cleared."""
    p = pr(n, reviews={"nodes": []}, **kw); p["commits"]["nodes"][0]["commit"]["status"] = None; return p
def labels(*l): return {"nodes": [{"name": x} for x in l]}
def moved(n=1, **kw):
    """Cleared at A, now at another head."""
    head = f"{n:x}" * 40
    return pr(n, head, commits={"nodes": [commit(A, status(desc(n))), commit(head)]}, **kw)

class Base(unittest.TestCase):
    def setUp(self):
        for p in ROOT.iterdir(): shutil.rmtree(p) if p.is_dir() else p.unlink()
        self.prs, self.diffs, self.writes, self.broken, self.history, self.reads = {}, {}, [], set(), [], []
        self.folders = {}
        self.rules = [{"type": "required_status_checks", "parameters": {"required_status_checks": [{"context": c} for c in ("CI", "lint", "never")]}}]
        M.gh = self.gh; self.flow(**S)
    def flow(self, **kw): (ROOT / "r").mkdir(exist_ok=True); (ROOT / "r" / "flow.json").write_text(json.dumps(kw))
    def add(self, *prs):
        for p in prs: self.prs[p["number"]] = p
        return prs[0]
    def gh(self, *a, stdin=None):
        text = " ".join(map(str, a)) + (stdin or "")
        if a[:2] == ("api", "user"): return "me\n"
        if "rules/branches/" in text:
            if "rules" in self.broken: raise RuntimeError("no rules")
            return json.dumps(self.rules)
        m = re.search(r"repos/o/r/contents/(.+?)\?ref=(\S+)", text)
        if m:
            self.reads.append(m[2]); return json.dumps([{"name": n} for n in self.folders[m[1]]])
        if "graphql" in a:
            if "qualifiedName" in text: got = {"ref": {"target": {"history": {"nodes": self.history}}}}
            elif "pullRequests(" in text: got = {"pullRequests": {"pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": list(self.prs.values())}}
            else:
                n = int(re.search(r"\b(?:n|num|number|pr)=(\d+)", text)[1])
                if ("read", n) in self.broken: raise RuntimeError("read failed")
                got = {"pullRequest": self.prs[n]}
            return json.dumps({"data": {"repository": got}})
        m = re.search(r"compare/\S+?\.\.\.([0-9a-f]{40})", text)
        if m:
            self.reads.append(m[1])
            if m[1] in self.broken: raise RuntimeError("diff unreadable")
            return self.diffs.get(m[1], DIFF)
        self.writes.append(a)
        if "--disable-auto" in a:
            if ("off", int(a[2])) in self.broken: raise RuntimeError("disable failed")
            self.prs[int(a[2])]["autoMergeRequest"] = None
        if "merge" in a and "--disable-auto" not in a and ("merge", int(a[2])) in self.broken: raise RuntimeError("refused")
        s = re.search(r"statuses/([0-9a-f]{40})", text)
        if s:
            f = dict(x.split("=", 1) for x in a if "=" in x)
            for p in self.prs.values():
                for c in p["commits"]["nodes"]:
                    if c["commit"]["oid"] == s[1]: c["commit"]["status"] = status(f["description"], 0, f["state"].upper())
        return ""
    def posted(self, sha):
        return [dict(x.split("=", 1) for x in a if "=" in x) for a in self.writes if any(str(x).endswith("statuses/" + sha) for x in a)]
    def merged(self): return [int(a[2]) for a in self.writes if "merge" in a and "--disable-auto" not in a]
    def asked(self): return [int(a[2]) for a in self.writes if "comment" in a]
    def holds(self, p, s=S): return M.holds("o/r", p, s, "me")

class Fingerprint(Base):
    def test_a_ignores_line_numbers_and_index_only(self):
        self.assertEqual(M.fingerprint(DIFF), M.fingerprint(DIFF.replace("-1,3 +1,3", "-40,3 +41,3").replace("111..222", "333..444")))
    def test_a_sees_lines_context_whitespace_path_and_routine(self):
        for old, new in (("+new", "+newer"), (" keep", " kept"), ("+new", "+  new"), ("+new", "+new "), ("b/f", "b/g"), ("def one", "def two")):
            self.assertNotEqual(M.fingerprint(DIFF), M.fingerprint(DIFF.replace(old, new)), new)
    def test_a_binary_index_line_counts(self):
        bin_ = "diff --git a/i b/i\nindex 111..222 100644\nBinary files a/i and b/i differ\n"
        for head in ("", DIFF): self.assertNotEqual(M.fingerprint(head + bin_), M.fingerprint(head + bin_.replace("222", "333")))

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
            with self.assertRaises(M.Refused): M.clear("o/r", 1, sha, False)
            self.assertEqual(self.writes, [])
    def test_b_300_files_is_unhashed_for_that_commit_only(self):
        p = self.add(fresh(1, changedFiles=300)); p["reviews"] = {"nodes": [review(-60)]}; head = p["headRefOid"]
        M.clear("o/r", 1, head, False)
        self.assertEqual(self.posted(head)[0]["description"], "#1 content unhashed"); self.assertEqual(self.holds(p), [])
        p["headRefOid"] = B; p["commits"]["nodes"].append(commit(B)); self.assertTrue(self.holds(p))

class Clearance(Base):
    def test_c_only_by_who_and_for_this_pr(self):
        got = M.clearance(pr(1, A), "me"); self.assertEqual((got["sha"], got["hash"], bool(got["again"])), (A, M.fingerprint(DIFF), False))
        self.assertTrue(got["at"])
        self.assertIsNone(M.clearance(pr(1, A), "other"))
        self.assertIsNone(M.clearance(pr(2, A, commits={"nodes": [commit(A, status(desc(1)))]}), "me"))
        self.assertIsNone(M.clearance(pr(1, A, commits={"nodes": [commit(A, status(desc(1), st="FAILURE"))]}), "me"))
        again = M.clearance(pr(1, A, commits={"nodes": [commit(A, status(desc(1, again=True)))]}), "me")
        self.assertEqual((again["again"], again["hash"]), (True, M.fingerprint(DIFF)))
    def test_c_newest_wins_and_force_push_counts(self):
        old, new = commit(B, status(desc(1, CHANGED), -60)), commit(A, status(desc(1), -10))
        for order in ([old, new], [new, old]):
            self.assertEqual(M.clearance(pr(1, A, commits={"nodes": order}), "me")["sha"], A)
        gone = pr(1, B, commits={"nodes": [commit(B)]}, timelineItems={"nodes": [{"beforeCommit": commit(A, status(desc(1)))["commit"]}]})
        self.assertEqual(M.clearance(gone, "me")["sha"], A); self.assertEqual(self.holds(gone), [])
    def test_c_retargeted_base_ends_it(self):
        self.diffs[A] = CHANGED; self.assertTrue(self.holds(pr(1, A, baseRefName="other")))

class Holds(Base):
    def test_d_ready_and_base_merged_in_hold_nothing(self):
        for ms in ("CLEAN", "UNSTABLE", "HAS_HOOKS"): self.assertEqual(self.holds(pr(mergeStateStatus=ms)), [], ms)
        self.assertEqual(self.holds(moved()), [])
    def test_d_each_reason(self):
        for kw in ({"state": "CLOSED"}, {"state": "MERGED"}, {"isDraft": True}, {"headRefName": "release-please--x"},
                   {"author": {"__typename": "Bot", "login": "b"}}, {"labels": labels("needs-operator")}, {"labels": labels("blocked")},
                   {"labels": labels("parked")}, {"reviews": {"nodes": []}}, {"reviews": {"nodes": [review(-60, who="someone")]}},
                   {"checks": checks(run("FAILURE"))}, {"checks": checks(run("TIMED_OUT"))}, {"checks": checks(legacy("FAILURE", "ci/x"))},
                   {"checks": checks(legacy("ERROR", "ci/x"))}, {"reviewThreads": {"nodes": [{"isResolved": False}]}},
                   {"commits": {"nodes": [commit("1" * 40)]}}, {"mergeStateStatus": "BLOCKED"}, {"mergeStateStatus": "BEHIND"},
                   {"mergeStateStatus": "DIRTY"}, {"mergeStateStatus": "UNKNOWN"},
                   {"reviews": {"nodes": [review(-60), review(-10, '<img alt="Outside diff">')]}},
                   {"reviews": {"nodes": [review(-10, "Outside diff range comments (2)")]}}):
            with self.subTest(kw=kw): self.assertEqual(len(self.holds(pr(**kw))), 1, self.holds(pr(**kw)))
        for s in ({}, {"auto_merge": False}, {"auto_merge": "true"}, {"auto_merge": True, "merge_method": "octopus"}):
            with self.subTest(s=s): self.assertEqual(len(self.holds(pr(), s)), 1)
        self.assertGreaterEqual(len(self.holds(pr(isDraft=True, labels=labels("blocked"), checks=checks(run("FAILURE"))))), 3)
    def test_d_changed_or_unreadable(self):
        p = moved(); self.diffs[p["headRefOid"]] = CHANGED; self.assertTrue(self.holds(p))
        self.broken.add(p["headRefOid"]); self.assertTrue(self.holds(p))
    def test_d_exceptions(self):
        for kw in ({"labels": labels("coderabbit_skip"), "reviews": {"nodes": []}},
                   {"reviews": {"nodes": []}, "comments": {"nodes": [note("No actionable comments were generated", -40)]}},
                   {"checks": checks(legacy("FAILURE", "rig/cleared"), legacy("ERROR", "CodeRabbit"))},
                   {"checks": checks(legacy("PENDING", "ci/x"), run(None))}, {"reviewThreads": {"nodes": [{"isResolved": True}]}},
                   {"reviews": {"nodes": [review(-60, "Outside diff range comments (2)")]}}):
            with self.subTest(kw=kw): self.assertEqual(self.holds(pr(**kw)), [])
        red = pr(checks=checks(run("FAILURE", "pr-state"), legacy("FAILURE", "pr-state/x")))
        self.assertEqual(self.holds(red, {**S, "ignore_checks": "^pr-state"}), []); self.assertTrue(self.holds(red, {**S, "ignore_checks": "^lint"}))
    def test_d_review_again_needs_a_review_of_that_commit_or_later(self):
        old, later = "c" * 40, "1" * 40
        def held(r=None, c=None):
            return self.holds(pr(1, later, reviews={"nodes": [r] if r else []}, comments={"nodes": [note(c, -10)] if c else []},
                                 commits={"nodes": [commit(old), commit(A, status(desc(1, again=True))), commit(later)]}))
        said = "No actionable comments. Reviewing files between " + B + " and "
        for r, c in ((review(-10, of=A), None), (review(-10, of=later), None), (None, said + A + "."), (None, said + later + ".")):
            self.assertEqual(held(r, c), [], (r, c))
        for r, c in ((review(-10, of=old), None), (None, said + old + "."), (None, "No actionable comments")):
            self.assertTrue(held(r, c), (r, c))
    def test_d_without_review_again_any_review_counts(self):
        self.assertEqual(self.holds(pr(1, A, reviews={"nodes": [review(-60, of="c" * 40)]})), [])

class Moved(Base):
    """Clearance after the head moved: cleared at A, now at 1111."""
    def case(self, was, now):
        p = moved(); self.diffs = {A: was, p["headRefOid"]: now}; self.broken = set(); return p
    def test_4_untouched_base_needs_the_same_blob(self):
        self.assertTrue(self.holds(self.case(index("1", "2"), index("1", "3"))))
        self.assertEqual(self.holds(self.case(index("1", "2"), index("1", "2"))), [])
        self.assertEqual(self.holds(self.case(index("1", "2"), index("4", "5"))), [])  # base merged in, same file touched
        two = lambda x: x + index("8", "9").replace("/f", "/g")
        self.assertTrue(self.holds(self.case(two(index("1", "2")), index("4", "5") + index("8", "0").replace("/f", "/g"))))
    def test_4_unreadable_cleared_diff_holds_without_failing(self):
        p = self.case(DIFF, DIFF); self.broken = {A}; self.add(p)
        self.assertIn("could not be read", " ".join(self.holds(p)))
        M.flag_changed("o/r", [p], S, "me", False); self.assertEqual(self.writes, [])
    def test_4_no_second_diff_at_the_cleared_head(self):
        self.assertEqual(self.holds(pr(1, A)), []); self.assertEqual(self.reads, [A])

class Merge(Base):
    def one(self, *prs, s=S):
        self.writes.clear(); self.prs = {}; self.add(*prs); M.merge_one("o/r", list(self.prs.values()), s, "me", False); return self.merged()
    def test_e_merges_one_p0_first_then_lowest(self):
        self.assertEqual(self.one(pr(3), pr(1), pr(2)), [1]); self.assertEqual(self.one(pr(1), pr(3, labels=labels("p0")), pr(2)), [3])
        self.assertEqual(self.one(pr(1, isDraft=True), pr(2)), [2]); self.assertEqual(self.one(pr(1, isDraft=True)), [])
    def test_e_method_head_and_subject(self):
        for method in ("merge", "squash", "rebase"):
            self.one(pr(1, A), s={"auto_merge": True, "merge_method": method})
            self.assertEqual([list(a) for a in self.writes], [["pr", "merge", "1", "-R", "o/r", "--" + method, "--match-head-commit", A, "--subject", "t1 (#1)"]])
    def test_e_auto_merge_off(self):
        for s in ({}, {"auto_merge": False}): self.assertEqual(self.one(pr(1), s=s), [])
    def test_e_red_base_lets_only_p0(self):
        self.history = [rollup(run("FAILURE"))]
        self.assertEqual(self.one(pr(1)), []); self.assertEqual(self.one(pr(1), pr(2, labels=labels("p0"))), [2])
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
    def stale(self, listed, current, broken=()):
        self.writes.clear(); self.prs = {}; self.add(*current); self.broken = set(broken)
        return M.merge_one("o/r", listed, S, "me", False)
    def test_3_rereads_before_merging(self):
        for kw in ({"labels": labels("blocked")}, {"isDraft": True}, {"mergeStateStatus": "BLOCKED"}):
            self.stale([pr(1)], [pr(1, **kw)]); self.assertEqual(self.writes, [], kw)
        pushed = moved(); self.diffs[pushed["headRefOid"]] = CHANGED
        self.stale([pr(1, A)], [pushed]); self.assertEqual(self.merged(), [])
        self.diffs = {}; self.stale([pr(1, A)], [moved()])
        self.assertIn("1" * 40, self.writes[0]); self.assertEqual(self.merged(), [1])
    def test_3_a_failure_lets_the_next_go(self):
        prs = [pr(1), pr(2), pr(3)]
        self.assertFalse(self.stale(prs, prs)); self.assertEqual(self.merged(), [1])
        self.assertTrue(self.stale(prs, prs, [("merge", 1)])); self.assertEqual(self.merged(), [1, 2])
        self.assertTrue(self.stale(prs, prs, [("read", 1)])); self.assertEqual(self.merged(), [2])
    def test_7_why_names_the_base_hold(self):
        def why():
            out, keep = io.StringIO(), sys.argv; sys.argv = ["merge-line.py", "--repo", "o/r", "why", "1"]
            try:
                with contextlib.redirect_stdout(out): M.main()
            finally: sys.argv = keep
            return out.getvalue()
        self.history = [rollup(run("FAILURE"))]; p = self.add(pr(1)); reason = M.base_hold("o/r", p, S)
        self.assertIn(reason, why()); p["state"] = "MERGED"; self.assertNotIn(reason, why())
    def test_e_unreadable_base_merges_nothing_but_still_asks(self):
        self.add(pr(1), fresh(2)); self.broken.add("rules")
        self.assertEqual(M.tick("o/r", False), 1); self.assertEqual((self.merged(), self.asked()), ([], [2]))

class Flag(Base):
    def flag(self, dry=False, s=S): return M.flag_changed("o/r", list(self.prs.values()), s, "me", dry)
    def off(self): return [int(a[2]) for a in self.writes if "--disable-auto" in a]
    def test_f_flags_changed_content_once(self):
        p = self.add(moved()); self.diffs[p["headRefOid"]] = CHANGED
        self.assertFalse(self.flag()); self.assertFalse(self.flag())
        self.assertEqual([x["state"] for x in self.posted(p["headRefOid"])], ["failure"]); self.assertEqual(len(self.writes), 1)
    def test_f_retargeted_same_head_is_flagged(self):
        self.add(pr(1, A)); self.diffs[A] = CHANGED; self.flag(); self.assertEqual([x["state"] for x in self.posted(A)], ["failure"])
    def test_f_disables_auto_merge_first(self):
        p = self.add(moved(autoMergeRequest={"enabledAt": z(-9)})); self.diffs[p["headRefOid"]] = CHANGED; self.flag()
        self.assertEqual(["off" if "--disable-auto" in a else "status" for a in self.writes], ["off", "status"])
    def test_1_consent_turns_every_auto_merge_off(self):
        armed = {"autoMergeRequest": {"enabledAt": z()}}
        def seed():
            self.writes.clear(); self.prs = {}; p = moved(3, **armed); self.diffs[p["headRefOid"]] = CHANGED
            self.add(fresh(1, **armed), pr(2, **armed), p, pr(4, headRefName="release-please--x", **armed),
                     pr(5, author={"__typename": "Bot", "login": "b"}, **armed), fresh(6))
        seed(); self.flag(); self.assertEqual(sorted(self.off()), [1, 2, 3])
        for off in ({}, {"auto_merge": False}):
            seed(); self.flag(s=off); self.assertEqual(self.off(), []); self.assertEqual(len(self.posted("3" * 40)), 1)
        seed(); self.flag(dry=True); self.assertEqual(self.writes, [])
    def test_f_nothing_to_say(self):
        self.add(moved(1), fresh(2), pr(3)); self.assertFalse(self.flag()); self.assertEqual(self.writes, [])
        p = self.add(moved(4)); self.broken.add(p["headRefOid"]); self.flag(); self.assertEqual(self.writes, [])
    def test_f_one_error_does_not_stop_the_rest(self):
        for n in (1, 2): self.diffs[self.add(moved(n, autoMergeRequest={"enabledAt": z()}))["headRefOid"]] = CHANGED
        self.broken.add(("off", 1)); self.assertTrue(self.flag()); self.assertEqual(len(self.posted("2" * 40)), 1)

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
    def test_what_does_not_count(self):
        for path in ("other/0001_x.sql", "db/0001_x.sql", "seeds/0001_x.sql"): self.assertFalse(self.held(self.adds(path)), path)
        self.diffs["1" * 40] = DIFF.replace("a/f b/f", "a/db/migrations/0001_a.sql b/db/migrations/0001_a.sql"); self.assertFalse(self.held(pr()))
        for off in (S, {**S, "ordered_paths": []}): self.assertFalse(self.held(self.adds("db/migrations/0001_x.sql"), off))
    def test_every_listed_folder_is_checked(self):
        self.folders["seeds"] = ["0009_z"]; self.assertTrue(self.held(self.adds("seeds/0001_x.sql")))
    def test_missing_folder_holds_nothing_other_failures_raise(self):
        p = self.adds("db/migrations/0001_x.sql"); fake = M.gh
        def failing(said):
            def gh(*a, **kw):
                if "/contents/" in " ".join(a): raise RuntimeError(said)
                return fake(*a, **kw)
            M.gh = gh
        failing("gh: Not Found (HTTP 404)"); self.assertFalse(self.held(p))
        for said in ("gh: Server Error (HTTP 500)", "gh: rate limit exceeded (HTTP 403)"):
            failing(said)
            with self.assertRaises(RuntimeError): M.order_hold("o/r", p, ORDER)
    def test_leading_digits_compare_as_numbers(self):
        self.folders["db/migrations"] = ["9_a.sql"]
        for want, name in ((False, "10_b.sql"), (True, "09_x.sql"), (True, "8_x.sql")): self.assertEqual(self.held(self.adds("db/migrations/" + name)), want, name)
        self.folders["db/migrations"] = ["9_a.sql", "10_b.sql"]; self.assertTrue(self.held(self.adds("db/migrations/10_c.sql")))
    def test_a_renamed_file_counts_as_added(self):
        for src in ("db/migrations/0005_e.sql", "drafts/x.sql"):
            p = pr(); self.diffs["1" * 40] = f"diff --git a/{src} b/db/migrations/0003_x.sql\nsimilarity index 100%\nrename from {src}\nrename to db/migrations/0003_x.sql\n"
            self.assertTrue(self.held(p), src)
    def test_unreadable_diff_holds(self):
        p = self.adds("db/migrations/0005_x.sql"); self.broken = {p["headRefOid"]}; self.assertTrue(self.held(p))
    def test_skip_label_needs_a_review_for_a_new_entry(self):
        bare = {"labels": labels("coderabbit_skip"), "reviews": {"nodes": []}}
        self.assertTrue(self.held(self.adds("db/migrations/0005_x.sql", **bare)))
        self.assertFalse(self.held(self.adds("db/migrations/0005_x.sql", labels=labels("coderabbit_skip"))))
        self.assertFalse(self.held(self.adds("other/0005_x.sql", **bare)))
    def test_base_hold_applies_it_to_p0(self):
        p = self.adds("db/migrations/0003_x.sql", labels=labels("p0")); self.assertTrue(M.base_hold("o/r", p, ORDER))
    def test_merge_stops_when_the_base_moved_and_the_next_goes(self):
        prs = [self.adds("db/migrations/0005_x.sql"), pr(2)]; self.add(*prs)
        M.merge_one("o/r", prs, ORDER, "me", False); self.assertEqual(self.merged(), [1])
        self.writes.clear(); self.folders["db/migrations"].append("0006_f")
        M.merge_one("o/r", prs, ORDER, "me", False); self.assertEqual(self.merged(), [2])

class ReviewOver(Base):
    S100 = {**S, "review_over": 100}
    def skip(self, add, delete, fn=pr, **kw): return fn(labels=labels("coderabbit_skip"), additions=add, deletions=delete, **kw)
    def test_skip_label_stops_counting_above_the_limit(self):
        got = self.holds(self.skip(60, 41, reviews={"nodes": []}), self.S100)
        self.assertEqual(len(got), 1, got); self.assertIn("coderabbit_skip", got[0])
        self.assertEqual(self.holds(self.skip(60, 40, reviews={"nodes": []}), self.S100), [])
        self.assertEqual(self.holds(self.skip(60, 41), self.S100), [])  # reviewed anyway
        for s in (S, {**S, "review_over": 0}): self.assertEqual(self.holds(self.skip(9000, 9000, reviews={"nodes": []}), s), [])
    def test_needs_review_and_queue(self):
        for add, limit, want in ((101, 100, True), (100, 100, False), (101, None, False), (101, 0, False)):
            p = self.skip(add, 0, fresh)
            self.assertEqual(bool(M.needs_review(p, None, limit)), want, (add, limit))
            self.assertEqual(M.next_review("o/r", [p], state(), at(0), limit=limit)[0], 1 if want else None, (add, limit))
    def test_tick_reads_the_setting(self):
        self.flow(**self.S100); self.add(self.skip(101, 0, fresh)); M.tick("o/r", False); self.assertEqual(self.asked(), [1])

class Reviews(Base):
    def next(self, s, m, *prs, **kw): return M.next_review("o/r", list(prs), s, at(m), **kw)[0]
    def test_g_discovers_only_reviewable(self):
        for p in (pr(), fresh(labels=labels("coderabbit_skip")), fresh(isDraft=True), fresh(headRefName="release-please--x"),
                  fresh(author={"__typename": "Bot", "login": "b"}), fresh(comments={"nodes": [note(ASK, -30, "me")]}),
                  fresh(comments={"nodes": [note(ASK, -200, "me"), note(ASK, -90, "me")]})):
            with self.subTest(p=p): self.assertIsNone(self.next(state(), 0, p))
        s = state(); self.next(s, 0, fresh(isDraft=True)); self.assertEqual(self.next(s, 1, fresh(2), fresh()), 2)  # a draft takes no place
        n, log = M.next_review("o/r", [fresh()], state(), at(0)); self.assertEqual((n, type(log)), (1, list))
    def test_g_blocked_prs_wait_in_place(self):
        for kw in ({"isDraft": True}, {"checks": checks(run("FAILURE"))}, {"checks": checks(run("TIMED_OUT"))}, {"reviewThreads": {"nodes": [{"isResolved": False}]}}):
            with self.subTest(kw=kw):
                s = state(); self.assertIsNone(self.next(s, 0, fresh(checks=checks(run("FAILURE")))))
                self.assertEqual(self.next(s, 1, fresh(**kw), fresh(2)), 2)
                self.assertEqual(self.next(s, 40, fresh(), pr(2)), 1)
    def test_g_blocked_or_parked_is_not_asked_needs_operator_is(self):
        for label, asked in (("blocked", 2), ("parked", 2), ("needs-operator", 1)):
            with self.subTest(label=label):
                s = {"queue": ["o/r#1", "o/r#2"]}
                self.assertEqual(self.next(s, 0, fresh(labels=labels(label)), fresh(2)), asked)
                if asked == 2: self.assertEqual(self.next(s, 40, fresh(), pr(2)), 1)  # label gone
    def test_g_running_and_ignored_checks_do_not_hold(self):
        self.assertEqual(self.next(state(), 0, fresh(checks=checks(run(None)))), 1)
        red = fresh(checks=checks(run("FAILURE", "pr-state / Record")))
        self.assertEqual(self.next(state(), 0, red, ignore="^pr-state"), 1); self.assertIsNone(self.next(state(), 0, red, ignore="^lint"))
    def test_g_ten_minutes_after_any_request(self):
        other = pr(2, comments={"nodes": [note(ASK, -9, "me")]}, reviews={"nodes": [review(-8)]})
        s = state(); self.assertIsNone(self.next(s, 0, fresh(), other)); self.assertEqual(self.next(s, 2, fresh(), other), 1)
    def test_g_unanswered_holds_the_next_for_30_minutes(self):
        s, p = state(), fresh(); self.assertEqual(self.next(s, 0, p, fresh(2)), 1); p["comments"]["nodes"].append(note(ASK, 0, "me"))
        self.assertIsNone(self.next(s, 11, p, fresh(2))); self.assertIsNone(self.next(s, 29, p, fresh(2))); self.assertEqual(self.next(s, 31, p, fresh(2)), 2)
    def test_g_a_newer_review_answers(self):
        for m, want in ((5, 2), (-5, None)):
            s, p = state(), fresh(); self.assertEqual(self.next(s, 0, p, fresh(2)), 1); p["comments"]["nodes"].append(note(ASK, 0, "me"))
            p["reviews"]["nodes"].append(review(m))
            self.assertIsNone(self.next(s, 9, p, fresh(2))); self.assertEqual(self.next(s, 11, p, fresh(2)), want)
    def test_g_unanswered_asked_once_more_after_an_hour(self):
        s, p = state(), fresh(); self.assertEqual(self.next(s, 0, p), 1); p["comments"]["nodes"].append(note(ASK, 0, "me"))
        self.assertIsNone(self.next(s, 59, p)); self.assertEqual(self.next(s, 61, p), 1); p["comments"]["nodes"].append(note(ASK, 61, "me"))
        for m in (125, 200, 500): self.assertIsNone(self.next(s, m, p))
    def limit(self, body, m):
        s, p = state(), fresh(); self.assertEqual(self.next(s, 0, p, fresh(2)), 1)
        p["comments"]["nodes"] += [note(ASK, 0, "me"), note(body, m)]; return s, p
    def test_g_rate_limit_requeues_in_front_and_waits(self):
        s, p = self.limit("Review rate limited. Try again in 12 minutes and 5 seconds.", 11)
        self.assertIsNone(self.next(s, 11, p, fresh(2))); self.assertIsNone(self.next(s, 23, p, fresh(2))); self.assertEqual(self.next(s, 25, p, fresh(2)), 1)
    def test_g_stale_or_walkthrough_limit_is_ignored(self):
        for body, m in (("Review rate limited. Try again in 40 minutes.", -50), ("## Walkthrough\nshows Review rate limited. Try again in 40 minutes.", 1)):
            s, p = self.limit(body, m); self.assertIsNone(self.next(s, 2, p, fresh(2))); self.assertEqual(self.next(s, 31, p, fresh(2)), 2)
    def test_g_closed_pr_leaves_the_queue(self):
        red = checks(run("FAILURE")); s = state()
        self.next(s, 0, fresh(checks=red), fresh(2, checks=red)); self.next(s, 1, fresh(2, checks=red))
        self.assertEqual(self.next(s, 2, fresh(), fresh(2)), 2)
    def test_6_another_repos_request_blocks_for_30_minutes(self):
        s = state(); self.assertEqual(M.next_review("o/s", [fresh(5)], s, at(0))[0], 5)
        for m in (11, 12, 29): self.assertIsNone(self.next(s, m, fresh()), m)
        self.assertEqual(self.next(s, 31, fresh()), 1)
    def test_g_review_again_queues_again(self):
        def p(again): return pr(1, A, reviews={"nodes": [review(-60)]}, comments={"nodes": [note(ASK, -200, "me"), note(ASK, -90, "me")]},
                                commits={"nodes": [commit(A, status(desc(1, again=again)))]})
        self.assertEqual(self.next(state(), 0, p(True), who="me"), 1)
        self.assertIsNone(self.next(state(), 0, p(False), who="me")); self.assertIsNone(self.next(state(), 0, p(True), who="other"))

class Tick(Base):
    def test_tick_merges_flags_and_asks_once(self):
        self.flow(**S, ignore_checks="^pr-state"); p = moved(3); self.diffs[p["headRefOid"]] = CHANGED
        self.add(pr(1, checks=checks(run("FAILURE", "pr-state"))), fresh(2), p)
        self.assertEqual(M.tick("o/r", False), 0)
        self.assertEqual((self.merged(), self.asked(), [x["state"] for x in self.posted("3" * 40)]), ([1], [2], ["failure"]))
        self.assertIn(("pr", "comment", "2", "-R", "o/r", "--body", ASK), self.writes); self.assertTrue(M.STATE.exists())
        del self.prs[1]; self.writes.clear(); M.tick("o/r", False); self.assertEqual(self.writes, [])
    def test_tick_review_again_is_asked(self):
        self.add(pr(1, A, commits={"nodes": [commit(A, status(desc(1, again=True)))]})); M.tick("o/r", False)
        self.assertEqual((self.merged(), self.asked()), ([], [1]))
    def test_h_dry_run_writes_nothing(self):
        p = moved(3, autoMergeRequest={"enabledAt": z()}); self.diffs[p["headRefOid"]] = CHANGED; self.add(pr(1), fresh(2), p)
        M.tick("o/r", True); self.assertEqual(self.writes, []); self.assertFalse(M.STATE.exists())
        M.STATE.parent.mkdir(parents=True, exist_ok=True); M.STATE.write_text('{"queue": []}'); M.tick("o/r", True)
        self.assertEqual((self.writes, M.STATE.read_text()), ([], '{"queue": []}'))
    def test_old_lock_is_taken_over(self):
        lock = M.STATE.with_suffix(".lock"); lock.parent.mkdir(parents=True); lock.touch(); os.utime(lock, (time.time() - 31,) * 2)
        self.add(fresh()); t = time.time(); self.assertEqual(M.tick("o/r", False), 0)
        self.assertLess(time.time() - t, 5); self.assertEqual(self.asked(), [1]); self.assertFalse(lock.exists())
    def test_h_bad_queue_is_refused_not_reset(self):
        M.STATE.parent.mkdir(parents=True); self.add(fresh())
        for text in ("{half", "{}"):
            M.STATE.write_text(text)
            try: rc = M.tick("o/r", False)
            except M.Refused: rc = 1
            self.assertNotEqual(rc, 0); self.assertEqual(M.STATE.read_text(), text); self.assertEqual(self.asked(), [])

class Load(Base):
    def line(self, head, *prs, s=S, queue=(), not_before=None):
        out = M.load("o/r", list(prs), s, "me", list(queue), not_before)
        got = [l for l in out if l.startswith(head)]
        self.assertEqual(len(got), 1, (head, out)); return got[0]
    def nums(self, text): return [int(n) for n in re.findall(r"#(\d+)", text)]
    def last(self, *prs, places=2):
        return M.load("o/r", list(prs), {**S, "ready_prs": places}, "me", [])[-1]
    def test_ready_is_non_drafts_ascending_with_places(self):
        got = self.line("ready:", pr(7), pr(2), pr(3, isDraft=True), s={**S, "ready_prs": 4})
        self.assertEqual(self.nums(got), [2, 7]); self.assertIn("of 4 places", got)
        self.assertIn("no limit set", self.line("ready:", pr(2)))
    def test_release_and_bot_prs_are_left_out_of_everything(self):
        bad = {"checks": checks(run("FAILURE"))}
        auto = [fresh(8, headRefName="release-please--x", **bad), fresh(9, author={"__typename": "Bot", "login": "b"}, **bad),
                fresh(10, isDraft=True, headRefName="release-please--y"), fresh(11, isDraft=True, author={"__typename": "Bot", "login": "b"})]
        out = M.load("o/r", [pr(1), *auto], {**S, "ready_prs": 2}, "me", [])
        self.assertEqual(self.nums("\n".join(out)), [1], out); self.assertTrue(out[-1].startswith("room"), out)
    def test_drafts_waiting_and_held_by_a_label(self):
        held = [pr(n, isDraft=True, labels=labels(l)) for n, l in ((3, "needs-operator"), (4, "blocked"), (5, "parked"))]
        got = self.line("drafts waiting for a place:", pr(6, isDraft=True, labels=labels("p0")), *held, pr(2, isDraft=True), pr(1))
        waiting, _, rest = got.partition("held by a label")
        self.assertEqual(self.nums(waiting), [2, 6]); self.assertIn("3", rest)
    def test_red_or_open_thread(self):
        prs = (pr(1), pr(2, checks=checks(run("FAILURE"))), pr(3, reviewThreads={"nodes": [{"isResolved": False}]}),
               pr(4, checks=checks(run("FAILURE", "pr-state"))), pr(5, reviewThreads={"nodes": [{"isResolved": True}]}),
               pr(6, isDraft=True, checks=checks(run("FAILURE"))))
        head = "ready but red or with an open thread:"
        self.assertEqual(self.nums(self.line(head, *prs, s={**S, "ignore_checks": "^pr-state"})), [2, 3])
        self.assertEqual(self.nums(self.line(head, *prs)), [2, 3, 4])
    def test_not_cleared_is_by_the_current_user(self):
        other = pr(3, commits={"nodes": [commit("3" * 40, status(desc(3), who="other"))]})
        self.assertEqual(self.nums(self.line("ready but not cleared:", pr(1), fresh(2), other, fresh(4, isDraft=True))), [2, 3])
    def test_queue_counts_this_repo_and_names_a_future_request_time_only(self):
        q = ["o/r#1", "o/s#2", "o/r#3", "o/rr#4"]
        got = self.line("review queue:", queue=q, not_before=z(30))
        self.assertTrue(got.startswith("review queue: 2"), got); self.assertIn(z(30), got)
        for t in (z(-30), None):
            self.assertEqual(self.line("review queue:", queue=q, not_before=t), "review queue: 2")
    def test_build_lanes(self):
        self.assertIn("at most 3", self.line("build lanes:", s={**S, "build_lanes": 3}))
        self.assertIn("at most 0", self.line("build lanes:", s={**S, "build_lanes": 0}))
        self.assertIn("no limit set", self.line("build lanes:"))
    def test_land_first_at_twice_the_places(self):
        d = lambda n, **kw: pr(n, isDraft=True, **kw)
        self.assertTrue(self.last(pr(1), pr(2), d(3)).startswith("room"))
        self.assertTrue(self.last(pr(1), pr(2), d(3), d(4)).startswith("land first"))
        self.assertTrue(self.last(d(1), d(2), d(3), d(4)).startswith("land first"))
        self.assertTrue(self.last(pr(1), pr(2), pr(3), pr(4), pr(5)).startswith("land first"))
        held = [d(n, labels=labels(l)) for n, l in ((4, "needs-operator"), (5, "blocked"), (6, "parked"))]
        self.assertTrue(self.last(pr(1), pr(2), d(3), *held).startswith("room"))
        self.assertTrue(self.last(places=0).startswith("land first"))
    def test_no_verdict_without_ready_prs(self):
        out = M.load("o/r", [pr(n) for n in range(1, 9)], {**S, "build_lanes": 1}, "me", [])
        self.assertFalse([l for l in out if l.startswith(("room", "land first"))], out)
    def test_limits_must_be_whole_numbers_from_zero(self):
        for k in ("ready_prs", "build_lanes"):
            for v in (True, False, "5", -1, 2.5):
                with self.subTest(k=k, v=v), self.assertRaises(M.Refused): M.load("o/r", [], {**S, k: v}, "me", [])
            self.assertIsInstance(M.load("o/r", [], {**S, k: 0}, "me", []), list)
    def test_command_prints_and_writes_nothing(self):
        def command():
            out, keep = io.StringIO(), sys.argv; sys.argv = ["merge-line.py", "--repo", "o/r", "load"]
            try:
                with contextlib.redirect_stdout(out): rc = M.main()
            finally: sys.argv = keep
            return rc, out.getvalue()
        moved_ = moved(3, autoMergeRequest={"enabledAt": z()}); self.diffs[moved_["headRefOid"]] = CHANGED
        self.flow(**S, ready_prs=2); self.add(pr(1), fresh(2), moved_)
        rc, out = command()
        self.assertEqual((rc, self.writes), (0, [])); self.assertFalse(M.STATE.exists())
        self.assertIn("ready: 3 (#1, #2, #3) of 2 places", out); self.assertIn("review queue: 0", out)
        text = json.dumps({"queue": ["o/r#9"], "not_before": z(30)}); M.STATE.parent.mkdir(parents=True, exist_ok=True); M.STATE.write_text(text)
        rc, out = command()
        self.assertEqual((rc, self.writes, M.STATE.read_text()), (0, [], text))
        self.assertIn("review queue: 1", out); self.assertIn(z(30), out)

class LimitedTypes(Base):
    TYPES = {**S, "limited_types": ["feat", "refactor", "perf"]}
    def out(self, *prs, places=5, s=TYPES): return M.load("o/r", list(prs), {**s, "ready_prs": places}, "me", [])
    def line(self, out, head):
        got = [l for l in out if l.startswith(head)]
        self.assertEqual(len(got), 1, (head, out)); return got[0]
    def nums(self, text): return [int(n) for n in re.findall(r"#(\d+)", text)]
    def test_places_count_listed_and_untyped_the_rest_have_no_limit(self):
        for title, limited in (("feat: x", True), ("feat(ui): x", True), ("FEAT(ui)!: x", True), ("Refactor!: x", True), ("perf: x", True),
                               ("fixture work", True), ("handle the fix: case", True), ("fix: x", False), ("Fix(ui)!: x", False),
                               ("chore: x", False), ("feature: x", False)):
            with self.subTest(title=title):
                out = self.out(pr(1, title=title))
                ready = self.line(out, "ready:")
                self.assertIn("of 5 places", ready); self.assertEqual(self.nums(ready), [1] if limited else [], out)
                self.assertEqual(self.nums("".join(l for l in out if l.startswith("ready, no limit:"))), [] if limited else [1], out)
    def test_mixed_line_and_the_other_lines_keep_every_pr(self):
        out = self.out(pr(1, title="feat: a"), fresh(2, title="fix: b"), pr(3, title="untyped"), fresh(4, title="docs: d"))
        self.assertTrue(self.line(out, "ready:").startswith("ready: 2 (#1, #3) of 5 places"), out)
        self.assertEqual(self.nums(self.line(out, "ready, no limit:")), [2, 4])
        self.assertEqual(self.nums(self.line(out, "ready but not cleared:")), [2, 4])
    def test_land_first_counts_limited_ready_and_waiting_drafts(self):
        def p(n, title, draft=False): return pr(n, title=title, isDraft=draft)
        two = (p(1, "feat: a"), p(2, "feat: b"))
        for verdict, prs in (("room", (*two, p(3, "feat: c", True), p(4, "fix: d"), p(5, "fix: e", True), p(6, "chore: f", True))),
                             ("room", tuple(p(n, "fix: x", n > 4) for n in range(1, 9))),
                             ("land first", (*two, p(3, "feat: c", True), p(4, "perf: d", True))),
                             ("land first", (*two, p(3, "untyped", True), p(4, "untyped too", True)))):
            with self.subTest(prs=[x["title"] for x in prs]): self.assertTrue(self.out(*prs, places=2)[-1].startswith(verdict))
    def test_empty_list_limits_nothing(self):
        out = self.out(*(pr(n, title="feat: x") for n in range(1, 6)), places=2, s={**S, "limited_types": []})
        self.assertEqual(self.nums(self.line(out, "ready:")), [], out)
        self.assertEqual(self.nums(self.line(out, "ready, no limit:")), [1, 2, 3, 4, 5]); self.assertTrue(out[-1].startswith("room"), out)
    def test_unset_is_todays_output(self):
        self.assertEqual(self.out(pr(1, title="fix: a"), pr(2, title="feat: b"), pr(3, title="fix: c", isDraft=True), places=2, s=S),
                         ["ready: 2 (#1, #2) of 2 places", "drafts waiting for a place: 1 (#3); held by a label: 0",
                          "ready but red or with an open thread: 0", "ready but not cleared: 0", "review queue: 0",
                          "build lanes: no limit set; count the running ones on the board", "room: a new lane may start"])
    def test_malformed_is_refused(self):
        for v in ("feat", 3, True, {}, ["feat", 3], [None], [["feat"]]):
            with self.subTest(v=v), self.assertRaises(M.Refused): self.out(s={**S, "limited_types": v})

def link(n=7, repo="o/r", kind="pull"): return f"https://github.com/{repo}/{kind}/{n}"
def card(i, status="In Progress", *refs, ticked=0, criteria=0, questions=0, updated=0, created=0):
    """`refs` are PR numbers of o/r or whole links; `updated` and `created` are days ago."""
    return {"id": i, "title": i, "status": status, "references": [link(r) if isinstance(r, int) else r for r in refs],
        "acceptanceCriteriaCompleted": ticked, "acceptanceCriteriaCount": criteria, "openQuestionCount": questions,
        "updatedAt": None if updated is None else z(-updated * 1440), "createdAt": z(-created * 1440)}
PLAN = {**S, "plan": "plan-dir"}

class BoardBase(Base):
    def setUp(self):
        super().setUp(); self.cards, self.edits, self.gone, self.asked_states, self.before = [], [], {}, [], []
        self.failing, self.error = set(), RuntimeError("backlog failed")
        M.board, M.pr_states = self.board, self.pr_states
    def board(self, plan, *a):
        self.assertEqual(plan, "plan-dir"); self.before.append(len(self.writes))
        if a[:3] == ("task", "list", "--json"):
            if "list" in self.failing: raise self.error
            return json.dumps({"tasks": [c for c in self.cards if c["status"] != "Done"]})
        self.assertEqual((a[:2], a[3]), (("task", "edit"), "-s")); self.assertIn(len(a), (5, 7))
        if len(a) == 7: self.assertEqual(a[5], "--append-notes")
        if a[2] in self.failing: raise self.error
        self.edits.append((a[2], a[4], a[6] if len(a) == 7 else ""))
        next(c for c in self.cards if c["id"] == a[2])["status"] = a[4]; return ""
    def pr_states(self, repo, numbers):
        self.assertEqual(repo, "o/r"); self.asked_states.append(sorted(numbers))
        if "states" in self.failing: raise self.error
        return {n: self.gone[n] for n in numbers if n in self.gone}
    def said(self, fn, *a):
        out = io.StringIO()
        with contextlib.redirect_stdout(out): got = fn(*a)
        return got, out.getvalue()

class Cards(BoardBase):
    def move(self, cards, prs=(), gone=None, dry=False, s=PLAN):
        self.cards, self.gone = cards, gone or {}; self.edits.clear(); self.asked_states.clear()
        bad, self.out = self.said(M.move_cards, "o/r", list(prs), s, dry); return bad
    def moves(self): return {i: st for i, st, _ in self.edits}
    def test_only_cards_that_link_a_pr_of_this_repo_are_touched(self):
        refs = ([], [link(repo="o/other")], [link(kind="issues")])
        self.assertEqual(self.move([card(f"PL-{i}", "To Do", *r) for i, r in enumerate(refs)], [pr(7)]), 0)
        self.assertEqual((self.edits, self.asked_states), ([], []))
        self.move([card("PL-1", "In Progress", link(repo="O/R"), link(8, "o/other"))], [pr(7)], {8: "MERGED"})
        self.assertEqual((self.moves(), self.asked_states), ({"PL-1": "In Review"}, []))
    def test_open_pr(self):
        for why, status, refs, prs, gone, want in (
                ("out of draft", "To Do", (7,), [pr(7)], {}, "In Review"),
                ("all drafts", "To Do", (7, 8), [pr(7, isDraft=True), pr(8, isDraft=True)], {}, None),
                ("one of two out of draft", "In Progress", (7, 8), [pr(7, isDraft=True), pr(8)], {}, "In Review"),
                ("one merged, one open", "In Progress", (7, 8), [pr(8)], {7: "MERGED"}, "In Review"),
                ("one merged, one draft", "In Progress", (7, 8), [pr(8, isDraft=True)], {7: "MERGED"}, None),
                ("already there", "In Review", (7,), [pr(7)], {}, None)):
            with self.subTest(why):
                self.assertEqual(self.move([card("PL-1", status, *refs)], prs, gone), 0)
                self.assertEqual(self.moves(), {"PL-1": want} if want else {})
    def test_merged_and_every_criterion_ticked_is_done(self):
        cards = [card("PL-1", "In Review", 7), card("PL-2", "In Progress", 8, ticked=2, criteria=2), card("PL-3", "To Do", 7, 9)]
        self.assertEqual(self.move(cards, gone={7: "MERGED", 8: "MERGED", 9: "CLOSED"}), 0)
        self.assertEqual(self.moves(), {"PL-1": "Done", "PL-2": "Done", "PL-3": "Done"})
        self.assertEqual(self.asked_states, [[7, 8, 9]])
    def test_in_review_goes_back_with_a_note_once(self):
        cards = [card("PL-1", "In Review", 7, ticked=1, criteria=5), card("PL-2", "In Review", 8, ticked=2, criteria=2),
                 card("PL-3", "In Review", 7, 8, ticked=1, criteria=5)]
        gone = {7: "MERGED", 8: "CLOSED"}
        self.assertEqual(self.move(cards, gone=gone), 0)
        self.assertEqual(self.moves(), {f"PL-{i}": "In Progress" for i in (1, 2, 3)})
        note_ = {i: n for i, _, n in self.edits}
        for i in ("PL-1", "PL-3"): self.assertIn("merged", note_[i]); self.assertRegex(note_[i], r"\b4\b")
        self.assertIn("closed without merging", note_["PL-2"])
        self.assertEqual(self.move(cards, gone=gone), 0); self.assertEqual(self.edits, [])
    def test_other_statuses_stay_when_not_finished(self):
        cards = [card("PL-1", "To Do", 7, criteria=1), card("PL-2", "In Progress", 8)]
        self.assertEqual(self.move(cards, gone={7: "MERGED", 8: "CLOSED"}), 0); self.assertEqual(self.edits, [])
    def test_unknown_state_leaves_the_card(self):
        cards = [card("PL-1", "In Review", 7, 99), card("PL-2", "In Review", 8, 99), card("PL-3", "In Progress", 99)]
        self.assertEqual(self.move(cards, gone={7: "MERGED", 8: "CLOSED"}), 0); self.assertEqual(self.edits, [])
    def test_dry_run_prints_and_writes_nothing(self):
        self.assertEqual(self.move([card("PL-1", "To Do", 7)], [pr(7)], dry=True), 0)
        self.assertEqual(self.edits, []); self.assertIn("PL-1", self.out)
    def test_without_a_plan_nothing_is_read(self):
        self.assertEqual(self.move([card("PL-1", "To Do", 7)], [pr(7)], s=S), 0); self.assertEqual(self.before, [])
    def test_a_plan_that_is_not_a_folder_name_is_one_error(self):
        for plan in (5, ["plan-dir"], ""):
            with self.subTest(plan=plan):
                self.assertEqual(self.move([card("PL-1", "To Do", 7)], [pr(7)], s={**S, "plan": plan}), 1); self.assertEqual(self.before, [])
    def test_failed_reads_are_one_error_line(self):
        for what in ("list", "states"):
            for error in (RuntimeError("boom"), M.subprocess.TimeoutExpired("x", 1)):
                with self.subTest(what=what, error=error):
                    self.failing, self.error = {what}, error
                    self.assertEqual(self.move([card("PL-1", "In Review", 7)]), 1); self.assertEqual(self.edits, [])
                    self.assertEqual(len(re.findall(r"(?m)^\S+ error", self.out)), 1, self.out)
    def test_a_failed_write_does_not_stop_the_others(self):
        for error in (RuntimeError("boom"), M.subprocess.TimeoutExpired("x", 1)):
            with self.subTest(error=error):
                self.failing, self.error = {"PL-1", "PL-3"}, error
                self.assertEqual(self.move([card(f"PL-{i}", "To Do", 7) for i in (1, 2, 3, 4)], [pr(7)]), 2)
                self.assertEqual(self.moves(), {"PL-2": "In Review", "PL-4": "In Review"})
    def test_tick_moves_cards_last_and_a_broken_board_stops_nothing(self):
        self.flow(**PLAN); self.add(pr(1), fresh(2)); self.cards = [card("PL-1", "To Do", 2)]
        self.assertEqual(self.said(M.tick, "o/r", False)[0], 0)
        self.assertEqual(self.edits, [("PL-1", "In Review", "")]); self.assertEqual(self.before[0], 2)
        M.STATE.unlink(); self.writes.clear(); self.before.clear(); self.failing = {"list"}
        self.assertEqual(self.said(M.tick, "o/r", False)[0], 1)
        self.assertEqual((self.merged(), self.asked(), self.before), ([1], [2], [2]))

class BoardLines(BoardBase):
    def lines(self, s=PLAN, prs=()):
        out = M.board_lines("o/r", list(prs), s); self.assertIsInstance(out, list); return out
    def having(self, out, *ids, without=()):
        got = [l for l in out if all(i in l for i in ids) and not any(i in l for i in without)]
        self.assertTrue(got, (ids, without, out)); return got[0]
    def seed(self):
        self.gone = {7: "MERGED", 8: "CLOSED"}
        self.cards = [card("PL-101", "In Progress", updated=40), card("PL-102", "In Progress", 7, criteria=2),
            card("PL-103", "In Progress", 8), card("PL-104", "To Do", questions=4, updated=40),
            card("PL-105", "To Do", updated=None, created=40), card("PL-106", "To Do", questions=9, updated=1, created=40),
            card("PL-107", "In Review", 9, updated=40)]
    def test_each_line(self):
        self.seed(); out = self.lines(prs=[pr(9)])
        self.assertRegex(self.having(out, "PL-101", "PL-102", "PL-103"), r"\b3\b")
        self.having(out, "PL-102", "PL-103", without=("PL-101",))
        self.having(out, "PL-104", "PL-105", without=("PL-101", "PL-106", "PL-107"))
        self.assertTrue([l for l in out if re.search(r"\b13\b", l)], out)
        self.assertEqual(self.edits, [])
    def test_without_a_plan_there_are_none(self):
        self.seed(); self.assertEqual((self.lines(S), self.before), ([], []))
    def test_an_unreadable_board_is_one_line(self):
        for error in (RuntimeError("boom"), M.subprocess.TimeoutExpired("x", 1)):
            with self.subTest(error=error):
                self.failing, self.error = {"list"}, error; self.assertEqual(len(self.lines()), 1)
    def test_load_command_prints_them_and_writes_nothing(self):
        self.seed(); self.flow(**PLAN); self.add(pr(9)); keep = sys.argv; sys.argv = ["merge-line.py", "--repo", "o/r", "load"]
        try: rc, out = self.said(M.main)
        finally: sys.argv = keep
        self.assertEqual((rc, self.writes, self.edits), (0, [], [])); self.assertFalse(M.STATE.exists())
        self.assertIn("ready: 1", out)
        for l in self.lines(prs=[pr(9)]): self.assertIn(l, out)
        self.assertIn("PL-105", out)

if __name__ == "__main__":
    with contextlib.redirect_stdout(io.StringIO()): unittest.main()
