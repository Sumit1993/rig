#!/usr/bin/env python3
"""What `check` and `clear` refuse in a PR's own account of itself. The fake GitHub and its fixtures are test_merge_line's."""
import json, os, shutil, tempfile, unittest
from pathlib import Path
from unittest import mock
from test_merge_line import A, B, M, ROOT, changed, pr
import test_merge_line as shared

def imports(a, b): return f"@@ -1 +1 @@\n-import {{ x }} from \"{a}\";\n+import {{ x }} from \"{b}\";"
MOVE = [changed("lib/new/pay.service.ts", "renamed", None, "lib/old/pay.service.ts", 0), changed("lib/new/tax.ts", "renamed", None, "lib/old/tax.ts", 0)]
SCOPE = "## Scope\n- move: `lib/new/**`\n- paths: `app/**`\n"

class Handoff(shared.Base):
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

if __name__ == "__main__": unittest.main(buffer=True)
