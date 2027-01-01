#!/usr/bin/env python3
"""Give a command the values it needs from an env file, without showing them to anyone.

  with-env.py FILE --names                  list the variable names, never a value
  with-env.py FILE NAME[,NAME] -- COMMAND   run COMMAND with only these variables added to its environment

COMMAND reads them from its environment. A secret that shows up in its output is replaced by [NAME]; a value the command
encodes first is not recognised. Database addresses are refused: a migration or seed runs through the project's own
commands, where guard.py checks the host.
"""
import os
import re
import subprocess
import sys
import threading
from pathlib import Path

LINE = re.compile(r"^\s*(?:export\s+)?([A-Za-z_]\w*)\s*=\s*(.*?)\s*$")
DATABASE = re.compile(r"^(postgres(ql)?|mysql|mariadb|mongodb(\+srv)?|rediss?)://", re.I)
PUBLIC = re.compile(r"(URL|ID|UUID)$")  # an address or an id may be shown, unless it carries a login


def parse(path):
    values = {}
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        match = LINE.match(line)
        if not match:
            continue
        name, value = match.groups()
        quoted = re.match(r"""(["'])(.*?)\1\s*(?:#.*)?$""", value)
        values[name] = quoted.group(2) if quoted else re.sub(r"(^|\s+)#.*$", "", value)
    return values


def copy(source, target, secrets):
    for raw in iter(source.readline, b""):
        for name, value in secrets:
            raw = raw.replace(value, f"[{name}]".encode())
        target.write(raw)
        target.flush()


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
    databases = [name for name in names if DATABASE.match(values[name])]
    if databases:
        sys.exit(f"with-env: refused, a database address: {', '.join(databases)}")
    chosen = {name: values[name] for name in names}
    secrets = [(n, v.encode()) for n, v in chosen.items() if len(v) >= 6 and ("@" in v or not PUBLIC.search(n))]
    secrets.sort(key=lambda item: -len(item[1]))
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
