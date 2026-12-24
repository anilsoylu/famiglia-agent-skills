#!/usr/bin/env python3
"""Open a pull request that brings every vendored skill to its source's newest version.

  scripts/vendor-pr.py            work in a temporary clone, push a branch and open the PR with `gh`
  scripts/vendor-pr.py --dry-run  print the PR text and the changed files, push nothing

Safe to run on a schedule: it never touches this working tree, never merges, never runs the code it copies, and does
nothing while an earlier update PR is still open. Read the PR before you merge it: agents follow this text, and other
people wrote it.
"""
import json, re, subprocess, sys, tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRANCH = "chore/update-vendored-"
MANIFESTS = (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", ".codex-plugin/plugin.json",
             ".cursor-plugin/plugin.json")
TEXT = {".md", ".json", ".yaml", ".yml", ".txt"}


def run(*command, cwd=ROOT):
    out = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
    if out.returncode:
        sys.exit(f"{' '.join(command[:3])} failed: {(out.stderr or out.stdout).strip()}")
    return out.stdout.strip()


def sources(clone):
    return {s["repo"]: s for s in json.loads((clone / "vendor.json").read_text())["sources"]}


def quoted(names):
    """File and skill names as code. They come from other people, so none may end the code span and write Markdown."""
    return ", ".join("`" + re.sub(r"[`\x00-\x1f]", "?", n) + "`" for n in names) or "none"


def description(text):
    """The frontmatter description, which decides when an agent picks the skill."""
    found = re.search(r"^description:.*?(?=^\S|\Z)", text, re.M | re.S)
    return found[0] if found else ""


def bump(clone, summary):
    """Patch version in all four manifests, and a changelog entry on top. Returns the new version."""
    old = json.loads((clone / MANIFESTS[0]).read_text())["version"]
    major, minor, patch = old.split(".")
    new = f"{major}.{minor}.{int(patch) + 1}"
    for name in MANIFESTS:
        path = clone / name
        path.write_text(path.read_text().replace(f'"version": "{old}"', f'"version": "{new}"'))
    log = clone / "CHANGELOG.md"
    entry = f"# Changelog\n\n## {new} — {datetime.now():%Y-%m-%d}\n" + "".join(f"- {line}\n" for line in summary)
    log.write_text(log.read_text().replace("# Changelog\n", entry, 1))
    return new


def main():
    dry = "--dry-run" in sys.argv
    origin = run("git", "remote", "get-url", "origin")
    if not dry:
        pulls = json.loads(run("gh", "pr", "list", "--state", "open", "--limit", "100", "--json", "headRefName,url"))
        still_open = [p["url"] for p in pulls if p["headRefName"].startswith(BRANCH)]
        if still_open:
            print(f"An update is still open, merge or close it first: {still_open[0]}")
            return

    with tempfile.TemporaryDirectory() as tmp:
        clone = Path(tmp) / "repo"
        run("git", "clone", "-q", "--depth", "1", origin, str(clone))
        before = sources(clone)
        run(sys.executable, "scripts/sync-vendor.py", "--latest", cwd=clone)
        run("git", "add", "-A", cwd=clone)
        diff = run("git", "diff", "--cached", "--name-only", "-z", "--", "skills", "LICENSES", cwd=clone)
        changed = [name for name in diff.split("\0") if name]
        if not changed:
            print("Every vendored skill is up to date.")
            return

        summary, body = [], ["Brings the vendored skills to the newest version of their sources. Opened by"
                             " `scripts/vendor-pr.py`.", "", "## What changed", ""]
        for repo, src in sources(clone).items():
            names = sorted(n for n in src["skills"] if any(f.startswith(f"skills/{n}/") for f in changed))
            if names:
                short, old, new = "/".join(repo.rstrip("/").split("/")[-2:]), before[repo]["ref"], src["ref"]
                summary.append(f"Updated from `{short}` ({new[:7]}): {quoted(names)}.")
                body.append(f"- [`{short}`]({repo}/compare/{old}...{new}): {quoted(names)}")
        summary = summary or ["Updated the license files of vendored skills."]

        other = [f for f in changed if f.startswith("skills/") and Path(f).suffix not in TEXT]
        # Every vendored skill is in HEAD already; a SKILL.md deeper inside one is an ordinary file.
        moved = [f.split("/")[1] for f in changed if re.fullmatch(r"skills/[^/]+/SKILL\.md", f)
                 and description(run("git", "show", f"HEAD:{f}", cwd=clone)) != description((clone / f).read_text())]
        body += ["", "## Read before merging", "",
                 "- Text that tells an agent to do something new: run a command, open a link, send data, drop a"
                 " warning.",
                 "- Changed files besides text and data: " + quoted(other),
                 "- Changed descriptions, which decide when a skill is picked: " + quoted(moved),
                 "", "No check ran, because some checks run the vendored code. Read it, then run `scripts/check.sh` on"
                 " this branch."]
        run(sys.executable, "scripts/sync-readme.py", cwd=clone)
        version = bump(clone, summary)
        run("git", "add", "-A", cwd=clone)
        title = f"chore(skills): update vendored skills ({version})"
        if dry:
            print("\n".join([title, "", *body, "", run("git", "diff", "--cached", "--stat", cwd=clone)]))
            return
        # The time keeps it apart from a branch that a closed PR left behind.
        branch = f"{BRANCH}{version}-{datetime.now():%Y%m%d%H%M%S}"
        run("git", "switch", "-q", "-c", branch, cwd=clone)
        run("git", "commit", "-q", "-m", title, cwd=clone)
        run("git", "push", "-q", "origin", branch, cwd=clone)
        print(run("gh", "pr", "create", "--head", branch, "--title", title, "--body", "\n".join(body), cwd=clone))


if __name__ == "__main__":
    main()
