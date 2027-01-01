#!/usr/bin/env python3
"""Fixture tests for with-env.py and for profile.py render, which installs it. Stdlib only, no network, temp folders only.

Usage: python3 test_with_env.py
"""
import os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV_FILE = """# comment
export API_TOKEN="abc|secret#value 1" # note
PLAIN=plainsecret   # trailing
SINGLE='single$HOME'
EMPTY=
API_URL=https://example.test/api/v1
LOGIN_URL=https://me:hunter22@example.test
DATABASE_URL=postgres://u:p4ssword@db.example.test/x
"""
CHECK = ("import os, sys; e = os.environ; "
         "sys.exit(0 if (e['API_TOKEN'], e['PLAIN'], e['SINGLE']) == ('abc|secret#value 1', 'plainsecret', 'single$HOME') "
         "and 'DATABASE_URL' not in e else 9)")


def main():
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        env_file = home / "test.env"
        env_file.write_text(ENV_FILE)
        env = {k: v for k, v in os.environ.items() if k != "DATABASE_URL"}
        env["HOME"] = str(home)

        def run(script, *args):
            return subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True, env=env)

        def with_env(*args):
            return run(HERE / "with-env.py", env_file, *args)

        names = with_env("--names")
        results.append(("--names lists names and no value", names.stdout.split() == [
            "API_TOKEN", "PLAIN", "SINGLE", "EMPTY", "API_URL", "LOGIN_URL", "DATABASE_URL"]))
        values = with_env("API_TOKEN,PLAIN,SINGLE", "--", sys.executable, "-c", CHECK)
        results.append(("quotes, comments and export are parsed, nothing else is passed on", values.returncode == 0))
        shown = with_env("PLAIN,API_URL,LOGIN_URL", "--", "sh", "-c",
                         'echo "$PLAIN $API_URL $LOGIN_URL"; echo "$PLAIN" >&2; exit 7')
        results.append(("secrets are hidden on stdout, a plain address is not",
                        shown.stdout == "[PLAIN] https://example.test/api/v1 [LOGIN_URL]\n"))
        results.append(("secrets are hidden on stderr", shown.stderr == "[PLAIN]\n"))
        results.append(("the exit code is the command's", shown.returncode == 7))
        missing = with_env("NOPE,EMPTY", "--", "true")
        results.append(("a missing or empty name stops it", missing.returncode == 1 and "NOPE, EMPTY" in missing.stderr))
        database = with_env("DATABASE_URL", "--", "env")
        results.append(("a database address is refused, without showing it", database.returncode == 1
                        and "refused" in database.stderr and "p4ssword" not in database.stdout + database.stderr))

        helper = home / ".config" / "kickoff" / "with-env.py"
        run(HERE / "profile.py", "set", "chat_language=English")
        results.append(("render installs the helper next to the rules", helper.exists()
                        and helper.read_bytes() == (HERE / "with-env.py").read_bytes()))
        results.append(("a second render changes nothing", run(HERE / "profile.py", "render").stdout == "same\n"))
        helper.write_text("old")
        results.append(("render replaces an old helper", run(HERE / "profile.py", "render").stdout == "written\n"
                        and helper.read_bytes() == (HERE / "with-env.py").read_bytes()))
    for name, ok in results:
        print(f"{'ok  ' if ok else 'FAIL'}  {name}")
    failed = sum(not ok for _, ok in results)
    print(f"{len(results) - failed}/{len(results)} passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
