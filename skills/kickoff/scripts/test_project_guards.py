#!/usr/bin/env python3
"""Tests for project-guards.py. Stdlib only, temp dirs only.

Usage: python3 test_project_guards.py
"""
import json, subprocess, sys, tempfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("project-guards.py")
BASE = ["Edit(/.claude/hooks/**)", "Edit(/.claude/settings.json)", "Edit(/.claude/settings.local.json)"]


def run(root, *args):
    r = subprocess.run([sys.executable, str(SCRIPT), "--root", str(root), *args], capture_output=True, text=True)
    return r.returncode, r.stdout


def deny(root):
    return json.loads((root / ".claude" / "settings.json").read_text())["permissions"]["deny"]


def main():
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        code, out = run(root, "--dry-run")
        results.append(("dry run writes nothing", code == 0 and not (root / ".claude").exists() and "Edit(" in out))

        code, _ = run(root)
        results.append(("creates settings with the three rules", code == 0 and deny(root) == BASE))

        code, out = run(root)
        results.append(("second run is a no-op", code == 0 and "Nothing to do" in out and deny(root) == BASE))

        settings = root / ".claude" / "settings.json"
        settings.parent.mkdir(exist_ok=True)
        settings.write_text(json.dumps({"model": "x", "permissions": {"allow": ["Bash(ls:*)"],
                                                                      "deny": ["Read(./.env)"]}}))
        (root / "tests" / "acceptance").mkdir(parents=True)
        code, _ = run(root, "--acceptance", "tests/acceptance/")
        data = json.loads(settings.read_text())
        results.append(("keeps other keys and rules, appends in order",
                        code == 0 and data["model"] == "x" and data["permissions"]["allow"] == ["Bash(ls:*)"]
                        and deny(root) == ["Read(./.env)", *BASE, "Edit(/tests/acceptance/**)"]))

        code, out = run(root, "--detect")
        results.append(("detect lists the acceptance folder", code == 0 and out.split() == ["tests/acceptance"]))

        for bad in ("../outside", "/etc", "missing/dir"):
            code, _ = run(root, "--acceptance", bad)
            results.append((f"rejects acceptance path {bad}", code == 2))

        before = settings.read_text()
        settings.write_text("{ not json")
        code, _ = run(root)
        results.append(("invalid JSON exits 1 and leaves the file", code == 1
                        and settings.read_text() == "{ not json"))
        settings.write_text(before)

    failed = 0
    for name, ok in results:
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'}  {name}")
    print(f"{len(results) - failed}/{len(results)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
