#!/usr/bin/env python3
"""Tests for the threat-model line of env-check.sh. Run: python3 test_env_check.py"""
import os
import subprocess
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("env-check.sh")
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
ENV.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")


def threat_model(files=(), declined=False, repo=True):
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
        for name in files:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x\n")
        out = subprocess.run(["bash", str(SCRIPT)], cwd=root, env=env, capture_output=True, text=True, check=True).stdout
        return [line.split(": ", 1)[1] for line in out.splitlines() if line.startswith("threat-model: ")]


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
    got = threat_model(**args)
    if got != [want]:
        failed += 1
        print(f"FAIL {name}: want {want!r}, got {got!r}")
print(f"{len(CASES) - failed}/{len(CASES)} passed")
raise SystemExit(1 if failed else 0)
