#!/usr/bin/env python3
"""Tell the verify skill whether the working tree holds code it has not verified yet.

Default: prints a VERIFY-SCOPE block of `key: value` lines and always exits 0, so a skill can inject it at load time.
`--mark <fingerprint>` records that tree as verified: exit 0 marked, 1 not marked, 2 usage.

Usage: python3 verify-scope.py [--mark <fingerprint>]
"""
import hashlib, os, re, shutil, subprocess, sys, tempfile
from pathlib import PurePosixPath

LIST_MAX = 25
MARK_FILE = "famiglia-verified"
USAGE = "usage: verify-scope.py [--mark <fingerprint>]"
CI = re.compile(r"^(\.github/workflows/|\.github/actions/|\.circleci/|\.buildkite/|\.gitlab-ci|\.gitlab/|"
                r"azure-pipelines|bitbucket-pipelines|Jenkinsfile|\.travis\.yml|\.drone\.yml|\.woodpecker)")
TOOLING_DIRS = {".vscode", ".idea", ".claude", ".agents", ".cursor", ".codex"}
TOOLING = re.compile(r"^(\.gitignore|\.editorconfig|\.(prettier|eslint)ignore|\.(prettier|eslint|oxlint)rc(\..+)?|"
                     r"(prettier|eslint|oxlint)\.config\.[cm]?[jt]s|biome\.jsonc?|\.oxlintrc\.jsonc?)$")
TEST_DIRS = {"test", "tests", "__tests__", "spec", "e2e", "Tests", "UITests", "__snapshots__", "__Snapshots__"}
TEST_NAME = re.compile(r"\.(test|spec)\.|^test_.*\.py$|_test\.(go|py)$|^conftest\.py$|\.snap$")
DOC_EXT = {".md", ".txt", ".rst", ".adoc"}
DOC_NAMES = {"LICENSE", "LICENCE", "COPYING", "NOTICE", "AUTHORS", "CHANGELOG", "CODEOWNERS"}
# A doc extension inside these dirs, or with these names, can be app content or build input.
CONTENT_DIRS = {"app", "pages", "content", "public", "static", "assets", "res", "resources", "Resources",
                "requirements"}
DOC_EXT_CODE = re.compile(r"^(requirements|constraints).*\.txt$|^CMakeLists\.txt$")


class GitError(Exception):
    pass


def git(*args, env=None, check=True):
    r = subprocess.run(["git", *args], capture_output=True, env=env)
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
    if (TEST_DIRS & set(dirs) or TEST_NAME.search(name)
            or name.endswith("Tests.swift") and any(d.endswith("Tests") for d in dirs)):
        return "tests"
    ext = p.suffix.lower()
    if (ext in DOC_EXT or not ext and name.split("-")[0] in DOC_NAMES):
        if not CONTENT_DIRS & set(dirs) and not DOC_EXT_CODE.match(name):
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
        raise GitError("not a git repo; nothing to verify")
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
    git("add", "-A", env=env)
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


def ref_exists(ref):
    return git("rev-parse", "--verify", "-q", f"{ref}^{{commit}}", check=False)[0] == 0


def base_commit():
    """(revision to diff against or None, text for the `base:` line)."""
    if not ref_exists("HEAD"):
        return None, "none"
    default = None
    rc, out = git("symbolic-ref", "-q", "refs/remotes/origin/HEAD", check=False)
    if rc == 0 and ref_exists(out.strip()):
        default = out.strip()[len("refs/remotes/"):]
        branch = default.split("/", 1)[1]
    else:
        for name in ("main", "master"):
            if ref_exists(f"refs/heads/{name}"):
                default = branch = name
                break
    current = git("symbolic-ref", "-q", "--short", "HEAD", check=False)[1].strip()
    if default and current != branch:
        rc, out = git("merge-base", "HEAD", default, check=False)
        if rc == 0:
            sha = out.strip()
            return sha, f"{sha[:12]} (merge-base of HEAD and {default})"
    return "HEAD", "HEAD"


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


def recipes(code):
    found = []
    root_skills = ".claude/skills"
    names = ["verify"]
    if os.path.isdir(root_skills):
        names += sorted(n for n in os.listdir(root_skills) if n.startswith("verify-"))
    for name in names:
        path = f"{root_skills}/{name}/SKILL.md"
        if os.path.isfile(path):
            found.append(path)
            break
    packages = {str(d) for _, f in code for d in PurePosixPath(f).parents if str(d) != "."}
    for pkg in sorted(packages):
        path = f"{pkg}/{root_skills}/verify/SKILL.md"
        if os.path.isfile(path):
            found.append(path)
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
    if not code:
        print("result: skip (no code change)")
    elif verified == "this tree":
        print("result: skip (already verified)")
    else:
        print("result: run")


def mark(expected):
    enter_repo()
    with tempfile.TemporaryDirectory() as tmp:
        current = fingerprint(snapshot(tmp))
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
    except Exception as e:  # never fail a skill load
        print(f"error: {e}" if isinstance(e, GitError) else f"error: {type(e).__name__}: {e}")
        return 1 if args else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
