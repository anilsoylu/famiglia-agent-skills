#!/usr/bin/env python3
"""Give a command the values it needs from an env file, without showing them to anyone.

  with-env.py FILE --names                  list the variable names, never a value
  with-env.py FILE NAME[,NAME] -- COMMAND   run COMMAND with only these variables added to its environment

COMMAND reads them from its environment: `-- sh -c 'tool "$NAME"'`, in single quotes. A secret that shows up in its
output is replaced by [NAME]. Not recognised: a value the command encodes first, and one shorter than 6 characters.
Database settings are refused: a migration or seed runs through the project's own commands, where guard.py checks the
host.
"""
import os
import re
import subprocess
import sys
import threading
from pathlib import Path

START = re.compile(r"^[ \t]*(?:export[ \t]+)?([A-Za-z_]\w*)[ \t]*=[ \t]*(.*)$")
CLOSING = {'"': re.compile(r'((?:[^"\\]|\\.)*)"', re.S), "'": re.compile(r"([^']*)'")}
DATABASE_NAME = re.compile(r"^((DB|DATABASE|POSTGRES(QL)?|MYSQL|MARIADB|MONGO(DB)?|REDIS)(_|$)"
                           r"|PG(HOST|HOSTADDR|PORT|USER|PASSWORD|DATABASE|SERVICE|PASSFILE)$)", re.I)
DATABASE_VALUE = re.compile(r"^(jdbc:|(postgres(ql)?|mysql2?|mariadb|mongodb|rediss?|mssql|sqlserver|cockroachdb)"
                            r"(\+[\w.]+)?://)", re.I)
# Shown as they are: an id, and an address with nothing but a short lower-case path. Everything else counts as a secret.
ID_NAME = re.compile(r"(^|_)(ID|UUID)$")
SECRET_NAME = re.compile(r"SECRET|TOKEN|KEY|PASS|HOOK|AUTH|PRIVATE|CREDENTIAL", re.I)
PLAIN_URL = re.compile(r"^https?://[\w.-]+(:\d+)?(/[a-z][a-z0-9.-]{0,14})*/?$")


def parse(path):
    """Name -> value. A quoted value may run over several lines."""
    values, lines = {}, Path(path).read_text(encoding="utf-8-sig").splitlines()
    i = 0
    while i < len(lines):
        match = START.match(lines[i])
        i += 1
        if not match:
            continue
        name, value = match.groups()
        quote = value[:1]
        if quote not in CLOSING or not quote:
            values[name] = re.sub(r"(^|\s+)#.*$", "", value).strip()
            continue
        text, first = value[1:], i
        while not (closed := CLOSING[quote].match(text)):
            if i == len(lines):
                sys.exit(f"with-env: {path}, line {first}: the quote of {name} is never closed")
            text += "\n" + lines[i]
            i += 1
        value = closed.group(1)
        values[name] = re.sub(r'\\([n"])', lambda m: "\n" if m.group(1) == "n" else '"', value) if quote == '"' else value
    return values


def is_secret(name, value):
    return bool(SECRET_NAME.search(name)) or not (ID_NAME.search(name) or PLAIN_URL.match(value))


def copy(source, target, secrets):
    try:
        for raw in iter(source.readline, b""):
            for name, value in secrets:
                raw = raw.replace(value, f"[{name}]".encode())
            target.write(raw)
            target.flush()
    except BrokenPipeError:  # the reader, such as `head`, is done
        os.dup2(os.open(os.devnull, os.O_WRONLY), target.fileno())
    finally:
        source.close()  # the command gets the broken pipe too, instead of waiting for a reader


def main(args):
    if len(args) == 2 and args[1] == "--names":
        print("\n".join(parse(args[0])))
        return 0
    if len(args) < 4 or args[2] != "--":
        sys.exit((__doc__ or "").strip())
    path, names, command = args[0], args[1].split(","), args[3:]
    values = parse(path)
    missing = [name for name in names if not values.get(name)]
    if missing:
        sys.exit(f"with-env: not set in {path}: {', '.join(missing)}")
    databases = [name for name in names if DATABASE_NAME.match(name) or DATABASE_VALUE.match(values[name])]
    if databases:
        sys.exit(f"with-env: refused, a database setting: {', '.join(databases)}")
    chosen = {name: values[name] for name in names}
    # Output is read line by line, so each line of a longer value is hidden on its own.
    secrets = {(name, line.strip().encode()) for name, value in chosen.items() if is_secret(name, value)
               for line in (*value.split("\n"), value.replace("\n", "\\n")) if len(line.strip()) >= 6}
    secrets = sorted(secrets, key=lambda item: (-len(item[1]), item[0]))
    try:
        child = subprocess.Popen(command, env={**os.environ, **chosen}, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError as error:
        sys.exit(f"with-env: {command[0]}: {error.strerror}")
    threads = [threading.Thread(target=copy, args=(source, target.buffer, secrets))
               for source, target in ((child.stdout, sys.stdout), (child.stderr, sys.stderr))]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return child.wait()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
