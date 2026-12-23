#!/usr/bin/env python3
"""Tell the verify skill whether the working tree holds code it has not verified yet.

Default: prints a VERIFY-SCOPE block of `key: value` lines and always exits 0, so a skill can inject it at load time.
`--mark <fingerprint>` records that tree as verified: exit 0 marked, 1 not marked, 2 usage.

Usage: python3 verify-scope.py [--mark <fingerprint>]
"""
import hashlib, os, re, shutil, subprocess, sys, tempfile
from pathlib import PurePosixPath

LIST_MAX = 25
TIMEOUT = 30  # seconds per git command; a skill load must not hang on a huge untracked folder
MARK_FILE = "famiglia-verified"
USAGE = "usage: verify-scope.py [--mark <fingerprint>]"
CI = re.compile(r"^(\.github/workflows/|\.github/actions/|\.circleci/|\.buildkite/|\.gitlab-ci|\.gitlab/|"
                r"azure-pipelines|bitbucket-pipelines|Jenkinsfile|\.travis\.yml|\.drone\.yml|\.woodpecker)")
TOOLING_DIRS = {".vscode", ".idea", ".claude", ".agents", ".cursor", ".codex"}
TOOLING = re.compile(r"^(\.gitignore|\.editorconfig|\.(prettier|eslint)ignore|\.(prettier|eslint|oxlint)rc(\..+)?|"
                     r"(prettier|eslint|oxlint)\.config\.[cm]?[jt]s|biome\.jsonc?|\.oxlintrc\.jsonc?)$")
TEST_DIRS = {"test", "tests", "__tests__", "spec", "e2e", "Tests", "UITests", "__snapshots__", "__Snapshots__"}
TEST_NAME = re.compile(r"\.(test|spec)\.|^test_.*\.py$|_test\.(go|py)$|^conftest\.py$|\.snap$")
DOC_EXT = {".md", ".rst", ".adoc"}
DOC_DIRS = {"docs", "doc", "documentation", "plans"}
DOC_NAMES = {"LICENSE", "LICENCE", "COPYING", "NOTICE", "AUTHORS", "CHANGELOG", "CODEOWNERS", "README", "CONTRIBUTING",
             "AGENTS", "CLAUDE", "SECURITY", "CODE_OF_CONDUCT"}
# Below these dirs a folder name is a route or a feature, and a text file can be loaded by the app.
SOURCE_DIRS = {"src", "app", "pages", "routes", "content", "public", "static", "assets", "res", "resources", "Resources"}
SKILL_SCRIPT = os.path.join("scripts", os.path.basename(__file__))


class GitError(Exception):
    pass


def git(*args, env=None, check=True):
    r = subprocess.run(["git", *args], capture_output=True, env=env, timeout=TIMEOUT)
    if check and r.returncode:
        lines = os.fsdecode(r.stderr).strip().splitlines()
        fatal = [l for l in lines if l.startswith(("error:", "fatal:"))] or lines
        raise GitError(f"git {args[0]} failed: {fatal[0][:150] if fatal else f'exit {r.returncode}'}")
    return r.returncode, os.fsdecode(r.stdout)


def skip_reason(path):
    """Why a change to this path cannot change how the app runs, or None for code."""
    p = PurePosixPath(path)
    name, dirs = p.name, p.parts[:-1]
    if CI.match(path):
        return "ci"
    if TOOLING_DIRS & set(dirs) or TOOLING.match(name):
        return "tooling"
    # `src/tests/` holds tests, but `app/test/` and `pages/spec/` are routes.
    routes = [i for i, d in enumerate(dirs) if d in {"app", "pages", "routes"}]
    test_dirs = set(dirs[:routes[0]] if routes else dirs) | {d for d in dirs if d.startswith("__")}
    if (TEST_DIRS & test_dirs or TEST_NAME.search(name)
            or name.endswith("Tests.swift") and any(d.endswith("Tests") for d in dirs)):
        return "tests"
    ext = p.suffix.lower()
    if ext in DOC_EXT or not ext:
        if p.stem.split("-")[0] in DOC_NAMES or ext and not dirs:
            return "docs"
    if ext in DOC_EXT | {".txt"} and DOC_DIRS & set(dirs) and not SOURCE_DIRS & set(dirs):
        return "docs"
    return None


def enter_repo():
    try:
        rc, top = git("rev-parse", "--show-toplevel", check=False)
    except OSError as e:
        raise GitError(f"git is not runnable here ({e.strerror})")
    if rc:
        r = subprocess.run(["git", "--version"], capture_output=True, text=True)
        if r.returncode:  # e.g. a sandbox that blocks the git binary
            first = (r.stderr or r.stdout).strip().splitlines()[:1]
            raise GitError(f"git is not runnable here ({first[0][:100] if first else f'exit {r.returncode}'})")
        raise GitError("not a git repo, or git refuses to read it")
    top = top.rstrip("\n")
    os.chdir(top)
    return top


def git_path(name):
    return os.path.abspath(git("rev-parse", "--git-path", name)[1].rstrip("\n"))


def snapshot(tmp):
    """Stage the working tree into a throwaway index and object store; return the env that reads them."""
    index = os.path.join(tmp, "index")
    real = git_path("index")
    if os.path.exists(real):
        shutil.copy2(real, index)  # the index mtime is what lets git spot same-second edits
    objects = os.path.join(tmp, "objects")
    os.mkdir(objects)
    alternates = [git_path("objects"), os.environ.get("GIT_ALTERNATE_OBJECT_DIRECTORIES")]
    env = dict(os.environ, GIT_INDEX_FILE=index, GIT_OBJECT_DIRECTORY=objects,
               GIT_ALTERNATE_OBJECT_DIRECTORIES=os.pathsep.join(a for a in alternates if a))
    git("-c", "core.compression=0", "add", "-A", env=env)
    return env


def fingerprint(env):
    digest = hashlib.sha256()
    for entry in git("ls-files", "-s", "-z", env=env)[1].split("\0"):
        if not entry:
            continue
        meta, path = entry.split("\t", 1)
        if skip_reason(path) is None:
            mode, blob = meta.split()[:2]
            digest.update(os.fsencode(f"{mode} {blob} {path}\0"))
    return digest.hexdigest()[:16]


def dirty_submodules(env):
    """Submodules and nested repos with uncommitted edits, which the parent's index can't show."""
    dirty = []
    for entry in git("ls-files", "-s", "-z", env=env)[1].split("\0"):
        if entry.startswith("160000 "):
            path = entry.split("\t", 1)[1]
            if (skip_reason(path) is None and os.path.exists(os.path.join(path, ".git"))
                    and git("-C", path, "status", "--porcelain", "--ignore-submodules=none")[1]):
                dirty.append(path)
    return dirty


def ref_exists(ref):
    return git("rev-parse", "--verify", "-q", f"{ref}^{{commit}}", check=False)[0] == 0


def base_commit():
    """(revision to diff against or None, text for the `base:` line)."""
    if not ref_exists("HEAD"):
        return None, "none"
    rc, out = git("symbolic-ref", "-q", "refs/remotes/origin/HEAD", check=False)
    refs = [out.strip()] if rc == 0 else []
    refs += ["refs/remotes/origin/main", "refs/remotes/origin/master", "refs/heads/main", "refs/heads/master"]
    ref = next((r for r in refs if ref_exists(r)), None)
    if not ref:
        return "HEAD", "HEAD (default branch unknown)"
    default = ref.split("/", 2)[2]
    branch = default.split("/", 1)[1] if ref.startswith("refs/remotes/") else default
    if git("symbolic-ref", "-q", "--short", "HEAD", check=False)[1].strip() == branch:
        return "HEAD", "HEAD"
    rc, out = git("merge-base", "HEAD", ref, check=False)
    if rc:
        return "HEAD", f"HEAD (no common commit with {default})"
    sha = out.strip()
    return sha, f"{sha[:12]} (merge-base of HEAD and {default})"


def changes(env, base):
    """(changed code files as (status, path), skipped counts by reason)."""
    out = git("diff", "--cached", "--name-status", "-z", "-M", *([base] if base else []), env=env)[1]
    code, skipped = [], {}
    parts = iter(out.split("\0"))
    for status in parts:
        if not status:
            continue
        status = status[0]
        old = next(parts)
        new = next(parts) if status in "RC" else old
        old_why, why = skip_reason(old), skip_reason(new)
        if why is None:
            code.append(("A" if old_why else status, new))
        elif old_why is None and status != "C":
            code.append(("D", old))  # code renamed into a skipped place
        else:
            skipped[why] = skipped.get(why, 0) + 1
    return code, skipped


def is_recipe(folder):
    """A SKILL.md that isn't an installed copy of this skill itself."""
    return os.path.isfile(f"{folder}/SKILL.md") and not os.path.exists(os.path.join(folder, SKILL_SCRIPT))


def recipes(code):
    found = []
    root_skills = ".claude/skills"
    names = ["verify"]
    if os.path.isdir(root_skills):
        names += sorted(n for n in os.listdir(root_skills) if n.startswith("verify-"))
    first = next((n for n in names if is_recipe(f"{root_skills}/{n}")), None)
    if first:
        found.append(f"{root_skills}/{first}/SKILL.md")
    packages = {str(d) for _, f in code for d in PurePosixPath(f).parents if str(d) != "."}
    found += [f"{pkg}/{root_skills}/verify/SKILL.md" for pkg in sorted(packages)
              if is_recipe(f"{pkg}/{root_skills}/verify")]
    return found


def stored_mark():
    try:
        with open(git_path(MARK_FILE), encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return ""


def report():
    top = enter_repo()
    with tempfile.TemporaryDirectory() as tmp:
        env = snapshot(tmp)
        current = fingerprint(env)
        base, base_text = base_commit()
        code, skipped = changes(env, base)
        dirty = dirty_submodules(env)
    code = [(st, f) for st, f in code if f not in dirty] + [("M", f"{f} (uncommitted edits inside)") for f in dirty]
    mark = stored_mark()
    verified = "this tree" if mark == current else "older tree" if mark else "never"
    changed = ", ".join(f"{s} {p}" for s, p in code[:LIST_MAX]).replace("\n", "?") or "none"
    if len(code) > LIST_MAX:
        changed += f", ... +{len(code) - LIST_MAX} more"
    print(f"root: {top}")
    print(f"fingerprint: {current}")
    print(f"verified: {verified}")
    print(f"base: {base_text}")
    print(f"changed: {changed}")
    print("skipped: " + (", ".join(f"{k} {v}" for k, v in sorted(skipped.items())) or "none"))
    print("recipe: " + (", ".join(recipes(code)) or "none"))
    if verified == "this tree" and not dirty:
        print("result: skip (already verified)" if code or base_text.startswith("HEAD (") else
              "result: skip (no code change)")
    elif not code:
        print("result: run (base unknown, find the change in git log)" if base_text.startswith("HEAD (") else
              "result: skip (no code change)")
    else:
        print("result: run")


def mark(expected):
    enter_repo()
    with tempfile.TemporaryDirectory() as tmp:
        env = snapshot(tmp)
        current, dirty = fingerprint(env), dirty_submodules(env)
    if dirty:
        print(f"not marked: uncommitted edits inside {', '.join(dirty)}")
        return 1
    if current != expected:
        print("not marked: the code changed since that scope; verify again")
        return 1
    with open(git_path(MARK_FILE), "w", encoding="utf-8") as f:
        f.write(current + "\n")
    print(f"marked: {current}")
    return 0


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if args and (len(args) != 2 or args[0] != "--mark" or not args[1]):
        print(USAGE)
        return 2
    if not args:
        print("VERIFY-SCOPE")
    try:
        if args:
            return mark(args[1])
        report()
    except subprocess.TimeoutExpired:
        print(f"error: git took over {TIMEOUT} s; is a large folder missing from .gitignore?")
        return 1 if args else 0
    except Exception as e:  # never fail a skill load
        print(f"error: {e}" if isinstance(e, GitError) else f"error: {type(e).__name__}: {e}")
        return 1 if args else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
