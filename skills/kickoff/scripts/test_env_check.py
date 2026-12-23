#!/usr/bin/env python3
"""Tests for env-check.sh: the threat-model line, and no credential in the db and remote lines.

Run: python3 test_env_check.py"""
import os
import subprocess
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("env-check.sh")
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
ENV.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")


def report(files=(), declined=False, repo=True, env_file="", remote=""):
    """The script's output lines for a throwaway project."""
    with tempfile.TemporaryDirectory() as tmp:
        root, stubs = Path(tmp, "app"), Path(tmp, "bin")
        root.mkdir()
        stubs.mkdir()
        for tool in ("gh", "docker"):  # keep the test off the network and the Docker daemon
            stub = stubs / tool
            stub.write_text("#!/bin/sh\nexit 1\n")
            stub.chmod(0o755)
        env = dict(ENV, PATH=f"{stubs}{os.pathsep}{ENV['PATH']}", GIT_CEILING_DIRECTORIES=tmp)
        if repo:
            subprocess.run(["git", "init", "-q"], cwd=root, env=env, check=True)
        if declined:
            subprocess.run(["git", "config", "--local", "kickoff.threat-model", "declined"], cwd=root, env=env, check=True)
        if remote:
            subprocess.run(["git", "remote", "add", "origin", remote], cwd=root, env=env, check=True)
        if env_file:
            (root / ".env").write_text(env_file + "\n")
        for name in files:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x\n")
        return subprocess.run(["bash", str(SCRIPT)], cwd=root, env=env, capture_output=True, text=True,
                              check=True).stdout.splitlines()


def values(key, lines):
    return [line.split(": ", 1)[1] for line in lines if line.startswith(key + ": ")]


CASES = [
    ("nothing there", {}, "none"),
    ("docs/security.md", {"files": ["docs/security.md"]}, "docs/security.md"),
    ("docs/security.md wins over another name", {"files": ["docs/security.md", "THREAT_MODEL.md"]}, "docs/security.md"),
    ("a file named like one", {"files": ["docs/threat-model.md"]}, "docs/threat-model.md"),
    ("a reporting policy is not a threat model", {"files": ["SECURITY.md"]}, "none"),
    ("a dependency's file doesn't count", {"files": ["node_modules/x/threat-model.md"]}, "none"),
    ("declined before", {"declined": True}, "declined"),
    ("a file beats an earlier no", {"declined": True, "files": ["docs/security.md"]}, "docs/security.md"),
    ("not a git repo", {"repo": False}, "none"),
]

failed = 0
for name, args, want in CASES:
    got = values("threat-model", report(**args))
    if got != [want]:
        failed += 1
        print(f"FAIL {name}: want {want!r}, got {got!r}")
# .env line -> the text after the key in its `db:` line. SEKRET marks what must never be printed.
DB_CASES = [
    ("DB_HOST=localhost", "host=localhost (local)"),
    ("DB_HOST='127.0.0.1'", "host=127.0.0.1 (local)"),
    ("DB_HOST=::1", "host=::1 (local)"),
    ("PGHOST=db.example.com:5432", "host=db.example.com (REMOTE)"),
    ("DATABASE_URL=postgres://u:SEKRET@localhost:5432/app", "host=localhost (local)"),
    ("DATABASE_URL=postgres://u:SEK@RET@db.example.com/app", "host=db.example.com (REMOTE)"),
    ("DATABASE_URL=postgres://db.example.com/app?sslmode=require", "host=db.example.com (REMOTE)"),
    ("DATABASE_URL=postgresql://u:SEKRET@[::1]:5432/app", "host=[::1] (REMOTE)"),
    ("DB_HOST=admin:SEKRET@db.example.com", "host=hidden (unreadable host)"),
    ("DB_HOST=oracle://admin:SEKRET@db.example.com/x", "host=hidden (unreadable host)"),
    ("DB_HOST=db.example.com?password=SEKRET", "host=hidden (unreadable host)"),
    ("DB_HOST=cache # SEKRET", "host=hidden (unreadable host)"),
    ("DATABASE_URL=postgres://SEKRET/x:pw@db.example.com/app", "host=hidden (unreadable host)"),
    ("DATABASE_URL=mysql://u:SEK/RET@db.example.com/x", "host=hidden (unreadable host)"),
    ("DB_HOST=${DB_HOST:-root:SEKRET@db}", "host=${DB_HOST} (unresolved variable)"),
    ("DATABASE_URL=postgres://u:${PW}@${PGHOST}/app", "host=${PGHOST} (unresolved variable)"),
    ("DB_HOST=$(op read SEKRET)", "host=hidden (unresolved variable)"),
]
for line, want in DB_CASES:
    lines = report(env_file=line)
    got = [v.split(" ", 2)[2] for v in values("db", lines)]
    if got != [want] or "SEK" in "\n".join(lines):
        failed += 1
        print(f"FAIL {line}: want {want!r}, got {got!r}")

REMOTES = [
    ("https://bob:SEKRET@example.com/x.git", "origin https://example.com/x.git"),
    ("https://bob:p@SEKRET@example.com/x.git", "origin https://example.com/x.git"),
    ("git@github.com:a/b.git", "origin git@github.com:a/b.git"),
]
for url, want in REMOTES:
    got = values("remote", report(remote=url))
    if got != [want]:
        failed += 1
        print(f"FAIL remote {url}: want {want!r}, got {got!r}")

total = len(CASES) + len(DB_CASES) + len(REMOTES)
print(f"{total - failed}/{total} passed")
raise SystemExit(1 if failed else 0)
