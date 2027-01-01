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
ASYNC_URL=postgresql+asyncpg://u:p4ssword@db.example.test/x
JDBC=jdbc:postgresql://db.example.test/x?password=p4ssword
DB_HOST=db.example.test
PGPASSWORD=p4ssword
SENDGRID=SG.sendgridsecret
VAULT_SECRET_ID=vaultsecret
SLACK_WEBHOOK_URL=https://hooks.slack.test/services/T0/B0/slacksecret
DEPLOY_URL=https://deploy.example.test/run?key=deploysecret
APP_UUID=6pth4s05peqc
PEM="-----BEGIN TEST BLOCK-----
q8rT2kLm9w==
-----END TEST BLOCK-----"
ONE_LINE_PEM="first-line\\nsecond-line"
AFTER=after-the-block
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
            "API_TOKEN", "PLAIN", "SINGLE", "EMPTY", "API_URL", "LOGIN_URL", "DATABASE_URL", "ASYNC_URL", "JDBC", "DB_HOST",
            "PGPASSWORD", "SENDGRID", "VAULT_SECRET_ID", "SLACK_WEBHOOK_URL", "DEPLOY_URL", "APP_UUID", "PEM",
            "ONE_LINE_PEM", "AFTER"]))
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
        for name in ("DATABASE_URL", "ASYNC_URL", "JDBC", "DB_HOST", "PGPASSWORD"):
            database = with_env(name, "--", "env")
            results.append((f"{name}: a database setting is refused, without showing it", database.returncode == 1
                            and "refused" in database.stderr and "p4ssword" not in database.stdout + database.stderr))
        for name in ("SENDGRID", "VAULT_SECRET_ID", "SLACK_WEBHOOK_URL", "DEPLOY_URL"):
            results.append((f"{name} is hidden", with_env(name, "--", "sh", "-c", f'echo "${name}"').stdout == f"[{name}]\n"))
        results.append(("an app id is not hidden",
                        with_env("APP_UUID", "--", "sh", "-c", 'echo "$APP_UUID"').stdout == "6pth4s05peqc\n"))
        pem = with_env("PEM", "--", "sh", "-c", 'echo "$PEM"; echo "$PEM" | wc -l >&2')
        results.append(("a value over several lines arrives whole and every line is hidden",
                        pem.stdout == "[PEM]\n" * 3 and pem.stderr.strip() == "3"))
        one_line = with_env("ONE_LINE_PEM", "--", "sh", "-c", 'printf "%s\\n" "$ONE_LINE_PEM" | wc -l; printf "%s\\n" "$ONE_LINE_PEM"')
        results.append(("\\\\n in double quotes is a line break", one_line.stdout.split() == [
            "2", "[ONE_LINE_PEM]", "[ONE_LINE_PEM]"]))
        broken = home / "broken.env"
        broken.write_text('GOOD=1\nOPEN="first\nkeymaterial=\n')
        unclosed = run(HERE / "with-env.py", broken, "--names")
        results.append(("an unclosed quote stops it, without showing the lines", unclosed.returncode == 1
                        and "OPEN" in unclosed.stderr and "keymaterial" not in unclosed.stdout + unclosed.stderr))
        try:
            pipe = subprocess.run(f"{sys.executable} {HERE / 'with-env.py'} {env_file} PLAIN -- yes | head -1", shell=True,
                                  capture_output=True, text=True, env=env, timeout=10)
            results.append(("a reader that stops early doesn't hang it", pipe.stdout == "y\n" and not pipe.stderr))
        except subprocess.TimeoutExpired:
            subprocess.run(["pkill", "-f", str(env_file)])
            results.append(("a reader that stops early doesn't hang it", False))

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
