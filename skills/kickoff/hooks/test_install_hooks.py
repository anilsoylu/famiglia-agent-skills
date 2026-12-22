#!/usr/bin/env python3
"""Tests for install-hooks.py --probe. Stdlib only, temp dirs only, never touches the real ~/.claude.

Usage: python3 test_install_hooks.py
"""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

HOOKS = Path(__file__).resolve().parent
INSTALLER = HOOKS.parent / "scripts" / "install-hooks.py"


def run_probe(guard_name_dir, tmp):
    """Write a settings.json whose guard command runs from guard_name_dir, and run --probe on it."""
    good = tmp / ".claude" / "hooks" / "famiglia"
    good.mkdir(parents=True)
    for name in ("guard.py", "stop-check.py", "secret-guard.py"):
        shutil.copyfile(HOOKS / name, good / name)
    guard_dir = good if guard_name_dir is None else guard_name_dir
    settings = {"hooks": {
        "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": f"python3 {guard_dir}/guard.py"}]}],
        "Stop": [{"hooks": [{"type": "command", "command": f"python3 {good}/stop-check.py"}]}],
        "UserPromptSubmit": [{"hooks": [{"type": "command", "command": f"python3 {good}/secret-guard.py"}]}],
    }}
    path = tmp / "settings.json"
    path.write_text(json.dumps(settings))
    return subprocess.run([sys.executable, str(INSTALLER), "--probe", "--settings", str(path)],
                          capture_output=True, text=True)


def main():
    failed = 0
    with tempfile.TemporaryDirectory() as d:
        r = run_probe(None, Path(d))
        if r.returncode != 0 or r.stdout.strip() != "probe: ok":
            failed += 1
            print(f"FAIL working hooks: exit {r.returncode}, stdout {r.stdout!r}, stderr {r.stderr!r}")
    with tempfile.TemporaryDirectory() as d:
        r = run_probe(Path(d) / "missing" / "hooks" / "famiglia", Path(d))
        if r.returncode != 1 or "probe failed: guard.py" not in r.stdout:
            failed += 1
            print(f"FAIL broken guard path: exit {r.returncode}, stdout {r.stdout!r}, stderr {r.stderr!r}")
    with tempfile.TemporaryDirectory() as d:  # a real install into an empty home, then a second run
        env = {**os.environ, "HOME": d}
        r, again = (subprocess.run([sys.executable, str(INSTALLER)], capture_output=True, text=True, env=env) for _ in "ab")
        hooks = json.loads((Path(d) / ".claude" / "settings.json").read_text())["hooks"]
        for event, name in (("PreToolUse", "guard.py"), ("Stop", "stop-check.py"), ("UserPromptSubmit", "secret-guard.py")):
            commands = [h["command"] for g in hooks.get(event, []) for h in g["hooks"]]
            copied = (Path(d) / ".claude" / "hooks" / "famiglia" / name).is_file()
            if not copied or len(commands) != 1 or name not in commands[0] or "Nothing to do" not in again.stdout:
                failed += 1
                print(f"FAIL install {name}: copied {copied}, commands {commands}, second run {again.stdout!r}")
    print("3 cases,", "all passed" if not failed else f"{failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
