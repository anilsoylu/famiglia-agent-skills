#!/usr/bin/env python3
"""Tests for secret-guard.py. Stdlib only, fake keys only (built at run time, so scanners stay quiet).

Usage: python3 test_secret_guard.py
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

HOOK = Path(__file__).resolve().parent / "secret-guard.py"
FAKE = "a1B2" * 12
CASES = (  # name, prompt, blocked
    ("Sentry token", "use sntry" + "s_" + FAKE, True),
    ("GitHub token", "gh" + "p_" + FAKE[:36], True),
    ("Anthropic key", "sk-" + "ant-api03-" + FAKE, True),
    ("AWS access key", "AKI" + "A" + "ABCD1234" * 2, True),
    ("private key", "-----BEGIN RSA " + "PRIVATE KEY-----", True),
    ("remote database URL", "postgres://u:" + "hunter22@db.example.com/x", True),
    ("key in the middle of a pasted log", "line one\nTOKEN=gh" + "p_" + FAKE[:36] + "\nline three", True),
    ("override prefix", "secret: gh" + "p_" + FAKE[:36], False),
    ("Turkish override prefix", " Gizli: gh" + "p_" + FAKE[:36], False),
    ("local database URL", "postgres://u:hunter22@127.0.0.1:5433/x", False),
    ("public PostHog key", "phc_" + FAKE, False),
    ("talk about a key", "put the sk- key in .env, then run it", False),
)


def run(stdin, home):
    r = subprocess.run([sys.executable, str(HOOK)], input=stdin, capture_output=True, text=True,
                       env={**os.environ, "HOME": str(home)})
    return r.returncode, r.stdout


def main():
    results = []
    with tempfile.TemporaryDirectory() as d:
        home = Path(d)
        for name, prompt, blocked in CASES:
            code, out = run(json.dumps({"prompt": prompt}), home)
            data = json.loads(out) if out else {}
            results.append((name, code == 0 and (data.get("decision") == "block") == blocked and FAKE[:36] not in out))
        _, out = run(json.dumps({"prompt": CASES[7][1]}), home)
        results.append(("the override tells Claude how to handle it", "additionalContext" in out))
        results.append(("garbage stdin", run("not json", home) == (0, "")))
        english = run(json.dumps({"prompt": CASES[1][1]}), home)[1]
        profile = home / ".config" / "kickoff" / "profile.json"
        profile.parent.mkdir(parents=True)
        profile.write_text(json.dumps({"chat_language": "Turkish"}))
        turkish = run(json.dumps({"prompt": CASES[1][1]}), home)[1]
        results.append(("the reason follows the profile's language", "`secret:`" in english and "`gizli:`" in turkish))
    failed = [name for name, ok in results if not ok]
    for name in failed:
        print(f"FAIL  {name}")
    print(f"{len(results) - len(failed)}/{len(results)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
