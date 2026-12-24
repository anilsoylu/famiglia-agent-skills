#!/usr/bin/env python3
"""Tests for vendor-pr.py with local git repositories and a fake `gh`. No network.

Run: python3 scripts/test_vendor_pr.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
ENV.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
           GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
SKILL = "---\nname: demo\ndescription: {}\nlicense: MIT\n---\n\n{}\n"
FAKE_GH = """#!{python}
import os, sys
open(os.environ["GH_LOG"], "a").write("\\x00".join(sys.argv[1:]) + "\\n\\n")
print(os.environ["GH_OPEN"] if sys.argv[2] == "list" else "https://example.test/pull/1")
"""


class VendorPr(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.source, self.repo, self.origin = self.tmp / "own" / "skills", self.tmp / "repo", self.tmp / "origin.git"
        self.write(self.source, {"LICENSE": "MIT\n", "demo/SKILL.md": SKILL.format("Old words.", "Old text.")})
        self.git(self.source, "init", "-q", "-b", "main")
        self.commit(self.source)

        version = {"version": "1.2.9"}
        self.write(self.repo, {
            ".claude-plugin/plugin.json": json.dumps(version), ".claude-plugin/marketplace.json": json.dumps(version),
            ".codex-plugin/plugin.json": json.dumps(version), ".cursor-plugin/plugin.json": json.dumps(version),
            "CHANGELOG.md": "# Changelog\n\n## 1.2.9 — 2026-01-01\n- Old.\n", "scripts/sync-readme.py": "",
            "vendor.json": json.dumps({"sources": [{
                "repo": str(self.source), "ref": self.git(self.source, "rev-parse", "HEAD"), "license": "MIT",
                "license_files": ["LICENSE"], "skills": {"demo": "demo"}}]})})
        for name in ("vendor-pr.py", "sync-vendor.py"):
            shutil.copy(HERE / name, self.repo / "scripts" / name)
        subprocess.run([sys.executable, "scripts/sync-vendor.py"], cwd=self.repo, env=ENV, check=True,
                       capture_output=True)
        self.git(self.repo, "init", "-q", "-b", "master")
        self.commit(self.repo)
        self.git(self.tmp, "clone", "-q", "--bare", str(self.repo), str(self.origin))
        self.git(self.repo, "remote", "add", "origin", str(self.origin))

        self.log = self.tmp / "gh.log"
        self.write(self.tmp / "bin", {"gh": FAKE_GH.replace("{python}", sys.executable)})
        (self.tmp / "bin" / "gh").chmod(0o755)

    def write(self, root, files):
        for name, text in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(text)

    def git(self, cwd, *args):
        out = subprocess.run(["git", *args], cwd=cwd, env=ENV, check=True, capture_output=True, text=True)
        return out.stdout.strip()

    def commit(self, cwd):
        self.git(cwd, "add", "-A")
        self.git(cwd, "commit", "-q", "-m", "x")

    def updates(self):
        return [b for b in self.branches() if b.startswith("chore/update-vendored-1.2.10-")]

    def update_source(self):
        self.write(self.source, {"demo/SKILL.md": SKILL.format("New words.", "New text."),
                                 "demo/run.sh": "echo hi\n"})
        self.commit(self.source)

    def call(self, *args, open_pulls="[]"):
        env = dict(ENV, PATH=f"{self.tmp / 'bin'}{os.pathsep}{ENV['PATH']}", GH_LOG=str(self.log), GH_OPEN=open_pulls)
        out = subprocess.run([sys.executable, "scripts/vendor-pr.py", *args], cwd=self.repo, env=env,
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    def branches(self):
        return self.git(self.origin, "branch", "--format=%(refname:short)").splitlines()

    def test_opens_one_pr_and_leaves_the_working_tree_alone(self):
        self.update_source()
        self.write(self.repo, {"notes.txt": "my unfinished work\n"})
        self.assertIn("https://example.test/pull/1", self.call())
        self.assertEqual(self.git(self.repo, "status", "--porcelain"), "?? notes.txt")
        (branch,) = self.updates()
        show = lambda path: self.git(self.origin, "show", f"{branch}:{path}")
        self.assertIn("New text.", show("skills/demo/SKILL.md"))
        self.assertIn('"version": "1.2.10"', show(".cursor-plugin/plugin.json"))
        self.assertTrue(show("CHANGELOG.md").startswith("# Changelog\n\n## 1.2.10 — "))
        self.assertIn("## 1.2.9 — 2026-01-01\n- Old.", show("CHANGELOG.md"))
        body = self.log.read_text()
        self.assertIn("besides text and data: `skills/demo/run.sh`", body)
        self.assertIn("is picked: `demo`", body)
        self.assertNotIn("merge\x00", body)

    def test_a_link_to_a_local_file_never_copies_its_contents(self):
        secret = self.tmp / "secret"
        secret.write_text("PRIVATE KEY\n")
        (self.source / "demo" / "notes.md").symlink_to(secret)
        (self.source / "NOTICE-x").symlink_to(secret)
        self.commit(self.source)
        self.call()
        (branch,) = self.updates()
        for path in ("skills/demo/notes.md", "LICENSES/skills/NOTICE-x"):
            self.assertEqual(self.git(self.origin, "show", f"{branch}:{path}"), str(secret))

    def test_a_branch_left_by_a_closed_pr_does_not_block_the_next_one(self):
        self.update_source()
        self.call()
        time.sleep(1.1)  # the branch name holds the time
        self.assertIn("https://example.test/pull/1", self.call())
        self.assertEqual(len(self.updates()), 2)

    def test_odd_file_names_are_listed_and_cannot_write_markdown(self):
        self.write(self.source, {"demo/r\u00fan.sh": "x\n", "demo/a` Closes #12 `.sh": "x\n",
                                 "demo/check": "#!/bin/sh\n",
                                 "demo/templates/SKILL.md": SKILL.format("Nested.", "x")})
        self.commit(self.source)
        text = self.call("--dry-run")
        for name in ("r\u00fan.sh", "a? Closes #12 ?.sh", "check"):
            self.assertIn(f"`skills/demo/{name}`", text)
        self.assertIn("is picked: none", text)

    def test_nothing_new_opens_nothing(self):
        self.assertIn("up to date", self.call())
        self.assertEqual(self.branches(), ["master"])

    def test_a_source_commit_outside_our_skills_opens_nothing(self):
        self.write(self.source, {"other/SKILL.md": "x\n"})
        self.commit(self.source)
        self.assertIn("up to date", self.call())

    def test_waits_while_an_update_is_open(self):
        self.update_source()
        pulls = json.dumps([{"headRefName": "chore/update-vendored-1.2.10", "url": "https://example.test/pull/7"}])
        self.assertIn("pull/7", self.call(open_pulls=pulls))
        self.assertEqual(self.branches(), ["master"])

    def test_dry_run_pushes_nothing_and_does_not_call_gh(self):
        self.update_source()
        self.assertIn("skills/demo/run.sh", self.call("--dry-run"))
        self.assertEqual(self.branches(), ["master"])
        self.assertFalse(self.log.exists())


if __name__ == "__main__":
    unittest.main()
