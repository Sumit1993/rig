#!/usr/bin/env python3
"""Behaviour tests for merge-line.py. No network: the module's gh() is a fake; AI_CONTEXT_ROOT is a temp dir."""
import atexit, contextlib, datetime as dt, importlib.util, io, json, os, re, shutil, sys, tempfile, time, unittest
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

def changed(name, status="modified", patch="@@\n-a\n+b", old=None, n=2):
    return {"filename": name, "previous_filename": old, "status": status, "additions": n, "deletions": 0, "changes": n, "patch": patch}

class Base(unittest.TestCase):
    def setUp(self):
        for p in ROOT.iterdir(): shutil.rmtree(p) if p.is_dir() else p.unlink()
        self.prs, self.diffs, self.writes, self.broken, self.history, self.reads = {}, {}, [], set(), [], []
        self.folders, self.stalls, self.body, self.files, self.found = {}, 0, "", None, {}
        self.rules = [{"type": "required_status_checks", "parameters": {"required_status_checks": [{"context": c} for c in ("CI", "lint", "never")]}}]
        M.gh = self.gh; self.flow(**S)
    def flow(self, **kw): (ROOT / "r").mkdir(exist_ok=True); (ROOT / "r" / "flow.json").write_text(json.dumps(kw))
    def add(self, *prs):
        for p in prs: self.prs[p["number"]] = p
        return prs[0]
    def gh(self, *a, stdin=None, timeout=60):
        if self.stalls and "graphql" in a: self.stalls -= 1; raise M.subprocess.TimeoutExpired("gh", timeout)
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
        if m := re.search(r"repos/o/r/pulls/(\d+)(/files)? *", text):
            if not m[2]: return json.dumps({"body": self.body, "base": getattr(self, "base", "0" * 40)})
            return "\n".join(map(json.dumps, [changed("f")] * self.prs[int(m[1])]["changedFiles"] if self.files is None else self.files))
        if m := re.search(r"repos/o/r/(commits|actions/runs)/(\S+)", text):
            if m[2] not in self.found: raise RuntimeError("HTTP 404")
            return self.found[m[2]]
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
    def test_d_a_cancelled_run_counts_until_a_newer_one_has_the_check(self):
        old, new = run("FAILURE", suite="CANCELLED"), {**run("SUCCESS"), "startedAt": z(-1)}
        self.assertEqual(self.holds(pr(checks=checks(old, new))), [])
        for c in ([old], [old, {**new, "name": "other"}], [old, {**new, "conclusion": "FAILURE"}], [run("FAILURE"), new]):  # the last passed only on a rerun
            self.assertTrue(self.holds(pr(checks=checks(*c))), c)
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
    def test_e_auto_merge_off(self):
        for s in ({}, {"auto_merge": False}): self.assertEqual(self.one(pr(1), s=s), [])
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
    def test_unreadable_diff_holds(self):
        p = self.adds("db/migrations/0005_x.sql"); self.broken = {p["headRefOid"]}; self.assertTrue(self.held(p))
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

class Reviews(Base):
    def next(self, s, m, *prs, **kw): return M.next_review("o/r", list(prs), s, at(m), **kw)[0]
    def test_g_discovers_only_reviewable(self):
        for p in (pr(), fresh(labels=labels("coderabbit_skip")), fresh(isDraft=True), fresh(headRefName="release-please--x"),
                  fresh(author={"__typename": "Bot", "login": "b"}), fresh(comments={"nodes": [note(ASK, -30, "me")]}),
                  fresh(comments={"nodes": [note(ASK, -200, "me"), note(ASK, -90, "me")]})):
            with self.subTest(p=p): self.assertIsNone(self.next(state(), 0, p))
        s = state(); self.next(s, 0, fresh(isDraft=True)); self.assertEqual(self.next(s, 1, fresh(2), fresh()), 2)  # a draft takes no place
        n, log = M.next_review("o/r", [fresh()], state(), at(0)); self.assertEqual((n, type(log)), (1, list))
    def test_g_blocked_or_parked_is_not_asked_needs_operator_is(self):
        for label, asked in (("blocked", 2), ("parked", 2), ("needs-operator", 1)):
            with self.subTest(label=label):
                s = {"queue": ["o/r#1", "o/r#2"]}
                self.assertEqual(self.next(s, 0, fresh(labels=labels(label)), fresh(2)), asked)
                if asked == 2: self.assertEqual(self.next(s, 40, fresh(), pr(2)), 1)  # label gone
    def test_g_ten_minutes_after_any_request(self):
        other = pr(2, comments={"nodes": [note(ASK, -9, "me")]}, reviews={"nodes": [review(-8)]})
        s = state(); self.assertIsNone(self.next(s, 0, fresh(), other)); self.assertEqual(self.next(s, 2, fresh(), other), 1)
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

class Tick(Base):
    def test_a_stalled_read_is_tried_again(self):
        self.add(pr(1)); self.stalls = 2; self.assertEqual(M.tick("o/r", False), 0); self.assertEqual(self.merged(), [1])
        self.stalls = 9
        with self.assertRaises(RuntimeError): M.tick("o/r", False)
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
            try: rc = M.tick("o/r", False)
            except M.Refused: rc = 1
            self.assertNotEqual(rc, 0); self.assertEqual(M.STATE.read_text(), text); self.assertEqual(self.asked(), [])

class LimitedTypes(Base):
    TYPES = {**S, "limited_types": ["feat", "refactor", "perf"]}
    def out(self, *prs, places=5, s=TYPES): return M.load("o/r", list(prs), {**s, "ready_prs": places}, "me", [])
    def line(self, out, head):
        got = [l for l in out if l.startswith(head)]
        self.assertEqual(len(got), 1, (head, out)); return got[0]
    def nums(self, text): return [int(n) for n in re.findall(r"#(\d+)", text)]
    def test_mixed_line_and_the_other_lines_keep_every_pr(self):
        out = self.out(pr(1, title="feat: a"), fresh(2, title="fix: b"), pr(3, title="untyped"), fresh(4, title="docs: d"))
        self.assertTrue(self.line(out, "ready:").startswith("ready: 2 (#1, #3) of 5 places"), out)
        self.assertEqual(self.nums(self.line(out, "ready, no limit:")), [2, 4])
        self.assertEqual(self.nums(self.line(out, "ready but not cleared:")), [2, 4])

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
            return json.dumps({"tasks": [c for c in self.cards if (c["status"] == "Done") == ("--status" in a)]})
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
    def test_load_names_a_done_card_with_an_open_pr(self):
        self.cards = [card("PL-1", "Done", 7), card("PL-2", "Done", 8), card("PL-3", "In Review", 7)]; self.gone = {8: "MERGED"}
        self.assertIn("done, but a PR is still open: 1 (PL-1)", M.board_lines("o/r", [pr(7, isDraft=True)], PLAN))
        self.failing = {"list"}; self.assertEqual(len(M.board_lines("o/r", [], PLAN)), 1)
    def test_tick_moves_cards_last_and_a_broken_board_stops_nothing(self):
        self.flow(**PLAN); self.add(pr(1), fresh(2)); self.cards = [card("PL-1", "To Do", 2)]
        self.assertEqual(self.said(M.tick, "o/r", False)[0], 0)
        self.assertEqual(self.edits, [("PL-1", "In Review", "")]); self.assertEqual(self.before[0], 2)
        M.STATE.unlink(); self.writes.clear(); self.before.clear(); self.failing = {"list"}
        self.assertEqual(self.said(M.tick, "o/r", False)[0], 1)
        self.assertEqual((self.merged(), self.asked(), self.before), ([1], [2], [2]))

if __name__ == "__main__":
    with contextlib.redirect_stdout(io.StringIO()): unittest.main()
