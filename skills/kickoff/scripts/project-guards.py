#!/usr/bin/env python3
"""Add Edit deny rules to a project's .claude/settings.json so the model can't change its own guardrails.

Always adds Edit(/.claude/hooks/**), Edit(/.claude/settings.json) and Edit(/.claude/settings.local.json); with
--acceptance, also Edit(/<path>/**) for each acceptance-test folder. An Edit rule covers Edit, Write and NotebookEdit,
and a leading / anchors the path at the project root. A deny holds in every permission mode, while the built-in
protection of .claude goes to the classifier in auto mode and is skipped in bypassPermissions.

Idempotent: rules already present stay, nothing is removed or reordered. Exits 1 without writing when the file is not
valid JSON. No .bak is written: the file sits in the repo, where git keeps the old version.

Usage: python3 project-guards.py [--dry-run] [--root DIR] [--acceptance PATH ...]
       python3 project-guards.py --detect [--root DIR]   # print folders that look like acceptance tests
"""
import difflib, json, os, subprocess, sys
from pathlib import Path

BASE = ("Edit(/.claude/hooks/**)", "Edit(/.claude/settings.json)", "Edit(/.claude/settings.local.json)")
SKIP = {".git", "node_modules", "vendor", "dist", "build", ".venv", "venv", "target", ".next"}


def project_root():
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return Path(r.stdout.strip() if r.returncode == 0 else os.getcwd())


def detect(root, depth=3):
    found = []
    for dirpath, dirnames, _ in os.walk(root):
        rel = Path(dirpath).relative_to(root)
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP) if len(rel.parts) < depth else []
        if rel.parts and rel.name.lower().startswith("acceptance"):
            found.append(rel.as_posix())
            dirnames[:] = []
    return found


def acceptance_rule(root, path):
    """The deny rule for an acceptance folder, or None when the path is not a folder inside the project."""
    p = Path(path)
    if p.is_absolute() or ".." in p.parts:
        return None
    full = (root / p).resolve()
    if not full.is_dir() or not full.is_relative_to(root.resolve()) or full == root.resolve():
        return None
    return f"Edit(/{full.relative_to(root.resolve()).as_posix()}/**)"


def main():
    args = sys.argv[1:]
    root, acceptance = None, []
    i = 0
    while i < len(args):
        if args[i] in ("--root", "--acceptance"):
            if i + 1 == len(args):
                print(f"error: {args[i]} needs a value")
                return 2
            if args[i] == "--root":
                root = Path(args[i + 1]).expanduser()
            else:
                acceptance.append(args[i + 1])
            i += 2
        else:
            i += 1
    root = root or project_root()
    if "--detect" in args:
        print("\n".join(detect(root)))
        return 0

    rules: list[str] = list(BASE)
    for path in acceptance:
        rule = acceptance_rule(root, path)
        if not rule:
            print(f"error: {path} is not a folder inside {root}")
            return 2
        rules.append(rule)

    settings_path = root / ".claude" / "settings.json"
    text = settings_path.read_text() if settings_path.exists() else ""
    try:
        settings = json.loads(text) if text.strip() else {}
        if not isinstance(settings, dict) or not isinstance(settings.get("permissions", {}), dict) \
                or not isinstance(settings.get("permissions", {}).get("deny", []), list):
            raise ValueError("unexpected shape")
    except ValueError as e:
        print(f"error: {settings_path} is not valid settings JSON ({e}); fix it by hand, nothing was written")
        return 1

    deny = settings.setdefault("permissions", {}).setdefault("deny", [])
    missing = [r for r in rules if r not in deny]
    if not missing:
        print("Nothing to do: the deny rules are in place.")
        return 0
    deny.extend(missing)
    new_text = json.dumps(settings, indent=2, ensure_ascii=False) + "\n"
    for r in missing:
        print(f"add deny {r}")
    if "--dry-run" in args:
        sys.stdout.writelines(difflib.unified_diff(text.splitlines(True), new_text.splitlines(True),
                                                   str(settings_path), f"{settings_path} (new)"))
        print("dry run: nothing written")
        return 0
    settings_path.parent.mkdir(parents=True, exist_ok=True)
    settings_path.write_text(new_text)
    print(f"done: {settings_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
