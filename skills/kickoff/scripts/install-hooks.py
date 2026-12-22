#!/usr/bin/env python3
"""Install the kickoff Claude Code hooks.

Copies guard.py, stop-check.py and secret-guard.py from hooks/ to ~/.claude/hooks/famiglia/, then adds their handlers
to ~/.claude/settings.json: guard.py on PreToolUse (Bash), stop-check.py on Stop (observe mode), secret-guard.py on
UserPromptSubmit. Idempotent: a handler
whose command already runs that file (with any flags, such as --enforce) is left as it is. Never removes or reorders
existing keys or hooks, and writes settings.json.bak before changing settings.json. Exits 1 without writing when
settings.json is not valid JSON.

--probe runs each installed handler command from settings.json against a throwaway git repo and checks it fires
(guard.py denies a commit on main, secret-guard.py blocks a fake key, stop-check.py exits cleanly). Writes and copies nothing; exits 1 on a failure.

Usage: python3 install-hooks.py [--dry-run | --probe] [--settings PATH]   # --dry-run prints the plan and diff
"""
import difflib, json, os, shlex, shutil, subprocess, sys, tempfile
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "hooks"
CLAUDE = Path.home() / ".claude"
DEST = CLAUDE / "hooks" / "famiglia"
SETTINGS = CLAUDE / "settings.json"
HANDLERS = (("PreToolUse", "Bash", "guard.py"), ("Stop", None, "stop-check.py"),
            ("UserPromptSubmit", None, "secret-guard.py"))


def find_command(settings, event, name):
    for g in settings.get("hooks", {}).get(event, []):
        for h in g.get("hooks", []):
            if f"hooks/famiglia/{name}" in h.get("command", ""):
                return h["command"]


def probe(settings):
    env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "t",
           "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    payloads = {
        "guard.py": {"hook_event_name": "PreToolUse", "tool_name": "Bash",
                     "tool_input": {"command": "git commit -m probe"}},
        "stop-check.py": {"hook_event_name": "Stop", "stop_hook_active": False},
        "secret-guard.py": {"hook_event_name": "UserPromptSubmit", "prompt": "AKI" + "A" + "ABCD1234" * 2},
    }
    failures = []
    with tempfile.TemporaryDirectory() as repo:
        for args in (["init", "-q", "-b", "main"], ["commit", "-q", "--allow-empty", "-m", "init"]):
            subprocess.run(["git", *args], cwd=repo, env=env, check=True, capture_output=True)
        for event, _, name in HANDLERS:
            cmd = find_command(settings, event, name)
            if not cmd:
                failures.append(f"{name}: handler missing from settings")
                continue
            try:
                r = subprocess.run(cmd, shell=True, input=json.dumps({**payloads[name], "cwd": repo}),
                                   capture_output=True, text=True, timeout=10, env=env)
            except subprocess.TimeoutExpired:
                failures.append(f"{name}: timed out after 10s")
                continue
            if r.returncode or r.stderr.strip():
                failures.append(f"{name}: exit {r.returncode}, stderr: {r.stderr.strip()[:200]}")
            elif name == "guard.py":
                try:
                    decision = json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"]
                except (ValueError, KeyError, TypeError):
                    decision = None
                if decision != "deny":
                    failures.append(f"{name}: expected a deny decision, got stdout: {r.stdout.strip()[:200]!r}")
            elif name == "secret-guard.py" and '"decision": "block"' not in r.stdout:
                failures.append(f"{name}: expected a block decision, got stdout: {r.stdout.strip()[:200]!r}")
    for f in failures:
        print(f"probe failed: {f}")
    if not failures:
        print("probe: ok")
    return 1 if failures else 0


def main():
    global SETTINGS
    dry = "--dry-run" in sys.argv
    if "--settings" in sys.argv:
        i = sys.argv.index("--settings") + 1
        if i == len(sys.argv):
            print("error: --settings needs a path")
            return 2
        SETTINGS = Path(sys.argv[i]).expanduser()
    text = SETTINGS.read_text() if SETTINGS.exists() else ""
    try:
        settings = json.loads(text) if text.strip() else {}
        if not isinstance(settings, dict):
            raise ValueError("top level is not an object")
    except ValueError as e:
        print(f"error: {SETTINGS} is not valid JSON ({e}); fix it by hand, nothing was written")
        return 1
    if "--probe" in sys.argv:
        return probe(settings)

    plan = []
    for _, _, name in HANDLERS:
        src, dst = SRC / name, DEST / name
        if not dst.exists():
            plan.append(("copy", src, dst, "install"))
        elif dst.read_bytes() != src.read_bytes():
            plan.append(("copy", src, dst, "update"))

    hooks = settings.setdefault("hooks", {})
    for event, matcher, name in HANDLERS:
        groups = hooks.setdefault(event, [])
        if any(f"hooks/famiglia/{name}" in h.get("command", "") for g in groups for h in g.get("hooks", [])):
            continue
        group = {"matcher": matcher} if matcher else {}
        group["hooks"] = [{"type": "command", "command": f"python3 {shlex.quote(str(DEST / name))}", "timeout": 10}]
        groups.append(group)
        plan.append(("hook", event, name))
    new_text = json.dumps(settings, indent=2, ensure_ascii=False) + "\n"
    settings_changed = any(p[0] == "hook" for p in plan)

    if not plan:
        print("Nothing to do: hooks are installed and up to date.")
        return 0
    for p in plan:
        print(f"{p[3]} {p[2]}" if p[0] == "copy" else f"add {p[1]} handler: python3 {DEST / p[2]}")
    if settings_changed and dry:
        sys.stdout.writelines(difflib.unified_diff(text.splitlines(True), new_text.splitlines(True),
                                                   str(SETTINGS), f"{SETTINGS} (new)"))
    if dry:
        print("dry run: nothing written")
        return 0

    DEST.mkdir(parents=True, exist_ok=True)
    for p in plan:
        if p[0] == "copy":
            shutil.copyfile(p[1], p[2])
    if settings_changed:
        if SETTINGS.exists():
            shutil.copyfile(SETTINGS, SETTINGS.with_name("settings.json.bak"))
        SETTINGS.write_text(new_text)
    print("done" + (f"; backup at {SETTINGS.with_name('settings.json.bak')}" if settings_changed and text else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
