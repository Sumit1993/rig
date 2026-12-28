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

def changed(name, status="modified", patch="@@\n-a\n+b", old=None, n=2):
    return {"filename": name, "previous_filename": old, "status": status, "additions": n, "deletions": 0, "changes": n, "patch": patch}
def imports(a, b): return f"@@ -1 +1 @@\n-import {{ x }} from \"{a}\";\n+import {{ x }} from \"{b}\";"
MOVE = [changed("lib/new/pay.service.ts", "renamed", None, "lib/old/pay.service.ts", 0), changed("lib/new/tax.ts", "renamed", None, "lib/old/tax.ts", 0)]
SCOPE = "## Scope\n- move: `lib/new/**`\n- paths: `app/**`\n"

class Handoff(Base):
    def faults(self, body, files, title="refactor: move lib", session=None, count=None):
        self.body, self.files = body, files; self.pr = self.add(pr(1, A, title=title, changedFiles=count or len(files)))
        return M.handoff.check(self.gh, "o/r", self.pr, ROOT, session)[0]
    def test_a_move_accounts_for_every_change(self):
        ok = changed("app/a.ts", patch=imports("../lib/old/pay.service", "../lib/new/pay.service")); feature = changed("app/export.ts", "added")
        self.assertEqual(self.faults(SCOPE, [*MOVE, ok]), []); self.assertIn("no `## Scope`", self.faults("", [*MOVE, ok], "chore: x")[0]); self.assertEqual(self.faults("", [ok], "fix: x"), [])
        self.assertIn("new app/export.ts", self.faults(SCOPE, [*MOVE, ok, feature])[0]); self.assertEqual(self.faults(SCOPE + "- new: `app/export.ts`, because the operator asked for export", [*MOVE, ok, feature]), [])
        self.faults(SCOPE, [*MOVE, ok, feature]); self.assertRaises(M.Refused, M.clear, "o/r", 1, A, False)
        self.body, self.files = SCOPE.replace("lib/new", "src/routes"), [changed("src/routes/pay.tsx", "renamed", None, "lib/pay.tsx", 0)]; self.assertIn("INSPECT: 1", M.handoff.check(self.gh, "o/r", {**self.pr, "changedFiles": 1}, ROOT)[1][-1]); self.files = [*MOVE, ok, feature]
        self.assertEqual(self.writes, []); M.clear("o/r", 1, A, False, chose="ship it"); self.assertEqual(len(self.writes), 1)
        for bad in (imports("../lib/old/pay.service", "../lib/new/tax"), '@@\n-const u = "/api/old/pay";\n+const u = "/api/new/pay";', '@@\n-import "./a";\n import "./b";\n+import "./a";', "@@\n-a();\n-b();\n+b();\n+a();", imports("https://x/old/a", "https://x/new/a")):
            self.assertIn("Not in", " ".join(self.faults(SCOPE, [*MOVE, ok, changed("app/b.ts", patch=bad)])), bad)
        for line in ("- edit: `**`, because all", "- edit: `app/b.ts`"): self.assertTrue(self.faults(SCOPE + line, [*MOVE, ok, changed("app/b.ts")]), line)
    def test_a_list_github_cut_short_comes_from_git(self):
        self.assertIn("git fetch", self.faults(SCOPE, MOVE, count=3747)[0]); d = Path(self.enterContext(tempfile.TemporaryDirectory())); (d / "lib/old").mkdir(parents=True); (d / "app").mkdir()
        git = lambda *a: M.subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false", *a], check=True, capture_output=True, text=True).stdout.strip()
        for i in range(3100): (d / f"lib/old/f{i}.ts").write_text(f"export const v{i} = {i};\n")
        (d / "app/a.ts").write_text('import { v1 } from "../lib/old/f1";\nrun(v1);\n'); git("init", "-q"); git("add", "."); git("commit", "-qm", "a"); self.base = git("rev-parse", "HEAD")
        (d / "lib/old").rename(d / "lib/new"); (d / "app/a.ts").write_text('import { v1 } from "../lib/new/f1";\nrun(v1);\n'); git("add", "."); git("commit", "-qm", "b"); clean = git("rev-parse", "HEAD")
        (d / "app/export.ts").write_text("x\n"); git("add", "."); git("commit", "-qm", "c"); mixed = git("rev-parse", "HEAD"); self.addCleanup(os.chdir, os.getcwd()); os.chdir(d)
        for head, n, want in ((clean, 3101, []), (mixed, 3102, ["Not in `## Scope`: new app/export.ts (+1 -0)"]), (clean, 3102, ["GitHub counts 3102 changed files and Git here counts 3101, so the list can't be trusted."])):
            self.body, self.files = SCOPE, MOVE; self.assertEqual(M.handoff.check(self.gh, "o/r", pr(1, head, title="refactor: x", changedFiles=n), ROOT)[0], want)
    def test_ui_evidence_is_real_current_and_built_with_the_skills(self):
        ui, home = [changed("web/a.tsx")], ROOT / "home"; logs = home / ".claude/projects/p"; logs.mkdir(parents=True); C, D = "c" * 40, "d" * 40; at_ = lambda sha: f"https://github.com/o/r/blob/{sha}/"; shot = at_(C)
        call = lambda name, **i: json.dumps({"message": {"content": [{"type": "tool_use", "name": name, "input": i}]}}); load, write = call("Skill", skill="frontend"), call("Edit", file_path="C:\\w\\web\\a.tsx")
        for name, rows in (("good-0001", [load, write]), ("late-0001", [write, load]), ("idle-0001", [load])): (logs / f"{name}.jsonl").write_text("\n".join(rows))
        made = lambda at, **f: json.dumps({"at": at, "files": {k.replace("_", "."): v for k, v in f.items()}}); self.found = {A: made("2", web="w"), C: made("3", a_png="s1", b_png="s1", README_md="s2"), D: made("1", old_png="s3"), "7": A + " success", "8": B + " success"}; gate = f"## Frontend gate\nran on {A[:9]}\n"
        with mock.patch.object(M.handoff, "HOME", home), mock.patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "", "CODEX_THREAD_ID": ""}):
            for body, session, want in (("", None, "no \"Frontend gate\""), (gate + "https://example.com/x.png", "good-0001", "no picture or report"), (gate + at_("e" * 40) + "c.png", "good-0001", "does not exist"), (gate + at_("main") + "README.md", "good-0001", "Pin this link"), (gate + shot + "README.md", "good-0001", "nor part of this PR"),
                    (gate + at_(D) + "old.png", "good-0001", "not made for this"), (gate + shot + "z.png", "good-0001", "not made for this"), (gate + "https://github.com/o/r/actions/runs/7", "good-0001", "no picture or report"),
                    (gate + shot + "a.png " + shot + "b.png", "good-0001", "the same file"), (gate + "https://github.com/o/r/actions/runs/8", "good-0001", "Run 8"), (gate.replace("a" * 9, "b" * 9) + shot + "a.png", "good-0001", "names no commit"),
                    *((gate + shot + "a.png", s, w) for s, w in ((None, "No session log"), ("fake-0001", "No session log"), ("idle-0001", "No session log"), ("late-0001", "had not loaded frontend")))):
                shutil.rmtree(ROOT / "state", True); self.assertIn(want, " ".join(self.faults(body, ui, "feat: x", session)), (body, session))
            for s in ("good-0001", None): self.assertEqual(self.faults(gate + shot + "a.png", ui, "feat: x", s), [])  # the second finds the lane's own check
            self.assertEqual(self.faults("", ui, "fix: a word"), [])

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
    def test_merged_and_every_criterion_ticked_is_done(self):
        cards = [card("PL-1", "In Review", 7), card("PL-2", "In Progress", 8, ticked=2, criteria=2), card("PL-3", "To Do", 7, 9)]
        self.assertEqual(self.move(cards, gone={7: "MERGED", 8: "MERGED", 9: "CLOSED"}), 0)
        self.assertEqual(self.moves(), {"PL-1": "Done", "PL-2": "Done", "PL-3": "Done"})
        self.assertEqual(self.asked_states, [[7, 8, 9]])
    def test_tick_moves_cards_last_and_a_broken_board_stops_nothing(self):
        self.flow(**PLAN); self.add(pr(1), fresh(2)); self.cards = [card("PL-1", "To Do", 2)]
        self.assertEqual(self.said(M.tick, "o/r", False)[0], 0)
        self.assertEqual(self.edits, [("PL-1", "In Review", "")]); self.assertEqual(self.before[0], 2)
        M.STATE.unlink(); self.writes.clear(); self.before.clear(); self.failing = {"list"}
        self.assertEqual(self.said(M.tick, "o/r", False)[0], 1)
        self.assertEqual((self.merged(), self.asked(), self.before), ([1], [2], [2]))

if __name__ == "__main__":
    with contextlib.redirect_stdout(io.StringIO()): unittest.main()
