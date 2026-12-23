#!/usr/bin/env python3
"""Tests that kickoff's scripts keep a copy of every file they replace. Run: python3 test_backups.py"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
failed = 0


def check(name, ok):
    global failed
    failed += not ok
    print(("ok   " if ok else "FAIL ") + name)


def run(script, *args, **env):
    clean = {k: v for k, v in os.environ.items() if k not in ("CODEX_HOME", "XDG_CONFIG_HOME")}
    return subprocess.run([sys.executable, str(HERE / script), *args], env=dict(clean, **env), capture_output=True,
                          text=True, check=True).stdout


with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp).resolve()
    agents = home / ".codex" / "agents"
    agents.mkdir(parents=True)
    (agents / "worker.toml").write_text("mine\n")
    run("install-agents.py", "--target", "codex", HOME=str(home))
    check("without --update a differing agent is untouched",
          (agents / "worker.toml").read_text() == "mine\n" and not list(agents.glob("*.bak")))
    run("install-agents.py", "--target", "codex", "--update", HOME=str(home))
    check("--update replaces the agent", (agents / "worker.toml").read_text() != "mine\n")
    check("--update keeps the old agent", (agents / "worker.toml.bak").read_text() == "mine\n")
    check("only the replaced agent gets a .bak", [p.name for p in agents.glob("*.bak")] == ["worker.toml.bak"])

    opencode = home / ".config" / "opencode"
    opencode.mkdir(parents=True)
    (opencode / "opencode.json").write_text('{"theme": "x"}')
    run("install-agents.py", "--target", "opencode", "--models", "small=inherit,medium=inherit,large=inherit",
        HOME=str(home))
    check("opencode.json keeps a copy", (opencode / "opencode.json.bak").read_text() == '{"theme": "x"}')

    old = "a\n<!-- start-anil-session:begin -->\nx\n<!-- start-anil-session:end -->\nb\n"
    project = home / "code" / "app"
    project.mkdir(parents=True)
    (project / "CLAUDE.md").write_text(old)
    backups = home / ".config" / "kickoff" / "backups"
    run("profile.py", "migrate", "--root", str(home / "code"), "--dry-run", HOME=str(home))
    check("migrate --dry-run writes nothing", (project / "CLAUDE.md").read_text() == old and not backups.exists())
    run("profile.py", "migrate", "--root", str(home / "code"), HOME=str(home))
    check("migrate swaps the block", "kickoff:begin" in (project / "CLAUDE.md").read_text())
    check("migrate keeps the old file", [p.read_text() for p in backups.rglob("CLAUDE.md")] == [old])

raise SystemExit(1 if failed else 0)
