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
    ("GitHub fine-grained token", "github" + "_pat_" + FAKE[:40], True),
    ("OpenAI project key", "sk-" + "proj-" + FAKE, True),
    ("OpenAI bare key", "sk-" + FAKE[:44], True),
    ("Stripe secret key", "sk" + "_live_" + FAKE[:24], True),
    ("Stripe webhook secret", "whs" + "ec_" + FAKE[:32], True),
    ("npm token", "np" + "m_" + FAKE[:36], True),
    ("Slack token", "xox" + "b-" + FAKE[:30], True),
    ("Google API key", "AI" + "za" + FAKE[:35], True),
    ("Supabase token", "sb" + "p_" + "a1b2" * 10, True),
    ("PostHog personal key", "ph" + "x_" + FAKE[:40], True),
    ("private key", "-----BEGIN RSA " + "PRIVATE KEY-----", True),
    ("remote database URL", "postgres://u:" + "hunter22@db.example.com/x", True),
    ("key in the middle of a pasted log", "line one\nTOKEN=gh" + "p_" + FAKE[:36] + "\nline three", True),
    ("override prefix", "secret: gh" + "p_" + FAKE[:36], False),
    ("override prefix, any case and leading space", " Secret: gh" + "p_" + FAKE[:36], False),
    ("local database URL", "postgres://u:hunter22@127.0.0.1:5433/x", False),
    ("compose service database URL", "postgres://app:devpass@db:5432/app", False),
    ("database URL with a variable", "postgres://user:${DB_PASSWORD}@db.example.com/x", False),
    ("minified JSON with a URL and an email", '{"r":"redis://localhost:6379","email":"a@b.com"}', False),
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
        _, out = run(json.dumps({"prompt": next(p for n, p, _ in CASES if n == "override prefix")}), home)
        results.append(("the override tells Claude how to handle it", "additionalContext" in out))
        results.append(("garbage stdin", run("not json", home) == (0, "")))
        english = run(json.dumps({"prompt": CASES[1][1]}), home)[1]
        profile = home / ".config" / "kickoff" / "profile.json"
        profile.parent.mkdir(parents=True)
        profile.write_text(json.dumps({"chat_language": "Turkish"}))
        turkish = run(json.dumps({"prompt": CASES[1][1]}), home)[1]
        results.append(("the reason follows the profile's language", "Your message" in english and "Mesajında" in turkish))
    failed = [name for name, ok in results if not ok]
    for name in failed:
        print(f"FAIL  {name}")
    print(f"{len(results) - len(failed)}/{len(results)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
