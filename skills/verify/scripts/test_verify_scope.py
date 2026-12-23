#!/usr/bin/env python3
"""Tests for verify-scope.py. Stdlib only, temp dirs only.

Usage: python3 test_verify_scope.py
"""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPT = Path(__file__).with_name("verify-scope.py")
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
ENV.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", XDG_CONFIG_HOME=os.devnull,
           GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
           GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
RESULTS = []


def check(name, ok):
    RESULTS.append((name, bool(ok)))


def git(root, *args):
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, env=ENV, check=True)
    return r.stdout


def run(root, *args):
    r = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=root, capture_output=True, text=True,
                       encoding="utf-8", env=ENV)
    return r.returncode, r.stdout


def scope(root):
    code, out = run(root)
    fields = dict(l.split(": ", 1) for l in out.splitlines() if ": " in l)
    fields["code"], fields["out"] = code, out
    return fields


def write(root, path, text="x\n"):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def commit(root, message="c"):
    git(root, "add", "-A")
    git(root, "commit", "-qm", message)


def repo(tmp, name, branch="feat/x"):
    """A repo with one commit on main, checked out on `branch`."""
    root = Path(tmp) / name
    root.mkdir()
    git(root, "init", "-q")
    git(root, "symbolic-ref", "HEAD", "refs/heads/main")
    write(root, "src/app.js", "one\n")
    write(root, "src/old.js", "old\n" * 5)
    write(root, ".gitignore", "ignored.js\n")
    commit(root)
    if branch != "main":
        git(root, "checkout", "-qb", branch)
    return root


def state(root):
    return (git(root, "status", "--porcelain"), git(root, "ls-files", "-s"), git(root, "diff", "--cached"),
            (root / ".git" / "index").read_bytes(), git(root, "count-objects", "-v"))


def test_flow(tmp):
    root = repo(tmp, "flow")
    s = scope(root)
    check("clean branch skips", s["code"] == 0 and s["result"] == "skip (no code change)"
          and s["changed"] == "none" and s["verified"] == "never" and s["recipe"] == "none"
          and s["out"].startswith("VERIFY-SCOPE\n") and s["out"].rstrip().endswith(s["result"])
          and "merge-base of HEAD and main" in s["base"] and Path(s["root"]).samefile(root))

    write(root, "src/app.js", "two\n")
    s = scope(root)
    check("code change says run", s["result"] == "run" and s["changed"] == "M src/app.js")
    fp = s["fingerprint"]
    git(root, "add", "-A")
    check("staging keeps the fingerprint", scope(root)["fingerprint"] == fp)

    code, out = run(root, "--mark", fp)
    s = scope(root)
    check("mark then skip", code == 0 and out == f"marked: {fp}\n" and s["verified"] == "this tree"
          and s["result"] == "skip (already verified)")

    commit(root)
    write(root, "README.md")
    s = scope(root)
    check("mark survives a commit and a later docs edit", s["fingerprint"] == fp
          and s["result"] == "skip (already verified)" and s["changed"] == "M src/app.js")

    write(root, "src/app.js", "three\n")
    s = scope(root)
    check("edit after mark says run and older tree", s["result"] == "run" and s["verified"] == "older tree")

    mark_file = root / ".git" / "famiglia-verified"
    before = mark_file.read_text()
    code, out = run(root, "--mark", fp)
    check("stale mark exits 1 and stores nothing", code == 1 and mark_file.read_text() == before
          and out == "not marked: the code changed since that scope; verify again\n")
    mark_file.unlink()
    code, _ = run(root, "--mark", "0" * 16)
    check("stale mark creates no file", code == 1 and not mark_file.exists())
    codes = [run(root, *a)[0] for a in (["--mark"], ["--mark", ""], ["--bogus"])]
    check("bad arguments exit 2", codes == [2, 2, 2] and "usage" in run(root, "--mark")[1])


def test_skips(tmp):
    groups = {
        "docs": ["README.md", "docs/a.rst", "docs/deep/b.txt", "NOTES.md", "pkg/README.md", "LICENSE", "LICENSE-MIT"],
        "tests": ["tests/a.js", "src/__tests__/b.js", "src/c.test.ts", "src/d.spec.js", "test_e.py", "f_test.go",
                  "conftest.py", "e2e/g.ts", "AppUITests/UITests/H.swift", "AppTests/ModelTests.swift"],
        "ci": [".github/workflows/ci.yml", ".gitlab-ci.yml"],
        "tooling": [".editorconfig", ".prettierrc", "eslint.config.mjs", "biome.json", ".vscode/s.json",
                    ".claude/settings.json", "pkg/.cursor/rules"],
    }
    for reason, paths in groups.items():
        root = repo(tmp, f"skip-{reason}")
        for path in paths:
            write(root, path)
        s = scope(root)
        check(f"{reason}-only change skips", s["result"] == "skip (no code change)"
              and s["skipped"] == f"{reason} {len(paths)}")

    paths = ["a.mdx", "content/post.md", "public/robots.txt", "requirements.txt", "CMakeLists.txt", "i18n/tr.json",
             "package.json", "pnpm-lock.yaml", "Dockerfile", ".env.example", "logo.png", "style.css", "thing.weird",
             "license.ts", "LICENSE.js", ".github/dependabot.yml", "proxies.txt", "src/prompts/system.md",
             "src/templates/welcome.txt", "src/docs/help.md", "app/test/page.tsx", "web/pages/spec/index.js"]
    root = repo(tmp, "conservative")
    for path in paths:
        write(root, path)
    s = scope(root)
    check("everything else counts as code", s["skipped"] == "none"
          and sorted(s["changed"].split(", ")) == sorted(f"A {p}" for p in paths))


def test_files(tmp):
    root = repo(tmp, "files")
    clean = scope(root)["fingerprint"]
    write(root, "ignored.js")
    check("ignored file is left out", scope(root)["fingerprint"] == clean)

    write(root, "src/new.js")
    s = scope(root)
    check("untracked file counts", s["fingerprint"] != clean and s["changed"] == "A src/new.js")
    write(root, "src/new.js", "y\n")
    check("untracked content changes the fingerprint", scope(root)["fingerprint"] != s["fingerprint"])
    (root / "src/new.js").unlink()
    check("removed untracked file drops out", scope(root)["fingerprint"] == clean)

    (root / "src/app.js").unlink()
    s = scope(root)
    check("deleted file counts", s["fingerprint"] != clean and s["changed"] == "D src/app.js")
    commit(root)
    check("committing a deletion keeps the fingerprint", scope(root)["fingerprint"] == s["fingerprint"])

    git(root, "mv", "src/old.js", "src/renamed.js")
    check("rename is reported once", "R src/renamed.js" in scope(root)["changed"]
          and "src/old.js" not in scope(root)["changed"])
    (root / "tests").mkdir()
    git(root, "mv", "src/renamed.js", "tests/renamed.js")
    check("code renamed into tests still counts", "D src/old.js" in scope(root)["changed"])

    write(root, "run.sh")
    before = scope(root)["fingerprint"]
    os.chmod(root / "run.sh", 0o755)
    check("mode changes the fingerprint", scope(root)["fingerprint"] != before)

    write(root, "src/ğ dir/şu dosya.js")
    s = scope(root)
    check("path with a space and Turkish letters", "A src/ğ dir/şu dosya.js" in s["changed"])

    for i in range(30):
        write(root, f"many/{i:02}.js")
    s = scope(root)
    total = s["changed"].count(", ")
    check("long list is cut", total == 25 and s["changed"].endswith(" more"))


def test_index_untouched(tmp):
    root = repo(tmp, "index")
    write(root, "src/app.js", "staged\n")
    git(root, "add", "src/app.js")
    write(root, "src/app.js", "unstaged\n")
    write(root, "untracked.js")
    (root / "src/old.js").unlink()
    git(root, "status")
    before = state(root)
    run(root, "--mark", scope(root)["fingerprint"])
    check("index, status and objects unchanged", state(root) == before)


def test_bases(tmp):
    root = repo(tmp, "default", branch="main")
    write(root, "src/app.js", "two\n")
    s = scope(root)
    check("default branch compares with HEAD", s["base"] == "HEAD" and s["result"] == "run")
    commit(root)
    check("committed work on the default branch is not listed", scope(root)["changed"] == "none")

    git(root, "update-ref", "refs/remotes/origin/trunk", "HEAD~1")
    git(root, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
    s = scope(root)
    check("origin/HEAD wins over local main", "origin/trunk" in s["base"] and s["changed"] == "M src/app.js")

    root = repo(tmp, "no-default", branch="dev")
    git(root, "branch", "-qD", "main")
    s = scope(root)
    check("unknown default branch never claims there is no change", s["base"].startswith("HEAD (")
          and s["changed"] == "none" and s["result"].startswith("run"))
    run(root, "--mark", s["fingerprint"])
    check("unknown default branch skips once marked", scope(root)["result"] == "skip (already verified)")
    git(root, "update-ref", "refs/remotes/origin/main", "HEAD")
    check("origin/main is found without origin/HEAD", "origin/main" in scope(root)["base"])

    root = repo(tmp, "orphan")
    git(root, "checkout", "-q", "--orphan", "lonely")
    commit(root, "unrelated")
    s = scope(root)
    check("no merge-base compares with HEAD", s["base"].startswith("HEAD (") and s["result"].startswith("run"))

    root = Path(tmp) / "empty"
    root.mkdir()
    git(root, "init", "-q")
    check("empty repo without commits skips", scope(root)["result"] == "skip (no code change)")
    write(root, "a.js")
    write(root, "b.js")
    git(root, "add", "a.js")
    s = scope(root)
    check("repo without commits counts all files as added",
          s["base"] == "none" and s["changed"] == "A a.js, A b.js" and s["result"] == "run")

    plain = Path(tmp) / "plain"
    plain.mkdir()
    s = scope(plain)
    check("not a repo exits 0 with an error", s["code"] == 0 and "not a git repo" in s["error"])
    check("mark outside a repo exits 1", run(plain, "--mark", "abc")[0] == 1)


def test_recipes(tmp):
    root = repo(tmp, "recipes")
    write(root, ".claude/skills/verify-web/SKILL.md")
    write(root, ".claude/skills/verify-api/SKILL.md")
    check("first sorted verify-* recipe", scope(root)["recipe"] == ".claude/skills/verify-api/SKILL.md")
    write(root, ".claude/skills/verify/SKILL.md")
    write(root, "apps/web/.claude/skills/verify/SKILL.md")
    write(root, "apps/api/.claude/skills/verify/SKILL.md")
    check("verify recipe wins, untouched package left out",
          scope(root)["recipe"] == ".claude/skills/verify/SKILL.md")
    write(root, "apps/web/src/a.js")
    check("changed package adds its recipe", scope(root / "apps/web/src")["recipe"]
          == ".claude/skills/verify/SKILL.md, apps/web/.claude/skills/verify/SKILL.md")


def test_own_copy_is_no_recipe(tmp):
    root = repo(tmp, "own")
    write(root, ".claude/skills/verify/SKILL.md")
    write(root, ".claude/skills/verify/scripts/verify-scope.py")
    check("an installed copy of this skill is not a recipe", scope(root)["recipe"] == "none")
    write(root, ".claude/skills/verify-app/SKILL.md")
    check("a project recipe next to it is found", scope(root)["recipe"] == ".claude/skills/verify-app/SKILL.md")


def test_submodule(tmp):
    lib, root = repo(tmp, "lib", branch="main"), repo(tmp, "super")
    git(root, "-c", "protocol.file.allow=always", "submodule", "add", "-q", str(lib), "libs/core")
    commit(root)
    fp = scope(root)["fingerprint"]
    check("clean submodule can be marked", run(root, "--mark", fp)[0] == 0
          and scope(root)["result"] == "skip (already verified)")
    write(root, "libs/core/src/app.js", "edited\n")
    s = scope(root)
    check("edit inside a submodule says run", s["result"] == "run" and "libs/core" in s["changed"])
    code, out = run(root, "--mark", s["fingerprint"])
    check("a dirty submodule can't be marked", code == 1 and "libs/core" in out)


def test_worktree(tmp):
    root = repo(tmp, "main-tree")
    linked = Path(tmp) / "linked"
    git(root, "worktree", "add", "-qb", "feat/y", str(linked))
    write(root, "src/app.js", "two\n")
    write(linked, "src/app.js", "two\n")
    run(root, "--mark", scope(root)["fingerprint"])
    s = scope(linked)
    check("linked worktree has its own mark", s["verified"] == "never" and s["result"] == "run")
    code, _ = run(linked, "--mark", s["fingerprint"])
    check("linked worktree can mark", code == 0 and scope(linked)["result"] == "skip (already verified)"
          and scope(root)["verified"] == "this tree")


def attempt(test):
    with tempfile.TemporaryDirectory() as tmp:
        try:
            test(tmp)
        except Exception as e:
            check(f"{test.__name__} raised {type(e).__name__}: {e}", False)


def main():
    tests = [f for name, f in globals().items() if name.startswith("test_")]
    with ThreadPoolExecutor(4) as pool:  # each test has its own temp dir
        list(pool.map(attempt, tests))
    failed = 0
    for name, ok in RESULTS:
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'}  {name}")
    print(f"{len(RESULTS) - failed}/{len(RESULTS)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
