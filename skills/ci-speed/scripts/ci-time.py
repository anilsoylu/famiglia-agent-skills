#!/usr/bin/env python3
"""Run a local CI command and record how long it took, so that ci-audit.py can report on local CI.

Whole run:      python3 ci-time.py [--name ci] -- bash scripts/ci-local.sh
One job in it:  python3 ci-time.py --job lint -- bun run lint
Already timed:  python3 ci-time.py --job lint --seconds 4.2 --exit 0

The command keeps its own input, output and exit code. Each record is one line in `ci-times.jsonl` in the clone's git
folder: it is never committed, and all worktrees of the clone share it. It holds the time, name, seconds, exit code and
commit, never the command itself. A job is recorded only inside a whole run; a whole run inside another one is not
recorded twice. When the record can't be written, the command still runs and only a warning is printed.
An interrupt sent to this script alone, not from the terminal, doesn't reach the command: send TERM instead.
"""
import argparse, errno, json, os, signal, subprocess, sys, time, uuid
from datetime import datetime, timezone

RUN, NAME = "CI_TIME_RUN", "CI_TIME_NAME"  # set for the command, so that its jobs know which run they belong to


def git(*args):
    try:
        out = subprocess.run(["git", *args], capture_output=True, text=True)
    except OSError:
        return ""
    return out.stdout.strip() if out.returncode == 0 else ""


def run(command, env):
    """The command's return code as Popen gives it: negative when a signal ended it."""
    try:
        # Keep inherited files open, for `cmd <(...)`, `>&3` and make's jobserver.
        child = subprocess.Popen(command, env=env, close_fds=False)
    except OSError as error:
        if error.errno == errno.ENOEXEC and command[0] != "/bin/sh":
            return run(["/bin/sh", *command], env)  # a script without a #! line, as a shell runs it
        print(f"ci-time: {command[0]}: {error.strerror}", file=sys.stderr)
        return 126 if error.errno == errno.EACCES else 127
    # The command has started, so it keeps the signal settings this script got. One that is ignored (nohup) stays so.
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGQUIT):
        if signal.getsignal(sig) != signal.SIG_IGN:
            # The terminal sends Ctrl-C to the command too, so it isn't passed on a second time.
            signal.signal(sig, lambda got, _: None if got == signal.SIGINT else child.send_signal(got))
    return child.wait()


def leave(code):
    """End the way the command did. A shell script stops on Ctrl-C only when its child died from the signal."""
    if -code in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGQUIT):
        signal.signal(-code, signal.SIG_DFL)
        os.kill(os.getpid(), -code)
    sys.exit(code if code >= 0 else 128 - code)


def measured(seconds, code):
    """--seconds and --exit as numbers. They come from shell variables, so a bad one must not fail the CI run."""
    try:
        seconds, code = float(seconds.replace(",", ".")), int(code)
    except ValueError:
        return None
    return (seconds, code) if 0 <= seconds < float("inf") else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", default="ci", help="name of the whole run (default: ci)")
    ap.add_argument("--job", help="name of one job inside the run")
    ap.add_argument("--seconds", help="record this time instead of running a command (needs --job)")
    ap.add_argument("--exit", default="0", help="exit code that goes with --seconds (default: 0)")
    ap.add_argument("command", nargs=argparse.REMAINDER, help="-- and the command to run")
    args = ap.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if bool(command) == (args.seconds is not None) or (args.seconds is not None and not args.job):
        ap.error("give a command after --, or --job with --seconds")

    parent = os.environ.get(RUN)
    record = bool(args.job) == bool(parent)
    entry = {"run": parent or uuid.uuid4().hex[:12], "name": os.environ.get(NAME, args.name) if parent else args.name,
             "job": args.job, "start": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    # Read before the command runs: it can change folders, commit or remove a worktree.
    folder = git("rev-parse", "--path-format=absolute", "--git-common-dir") if record else ""
    commit = git("rev-parse", "HEAD") if record else ""

    if args.seconds is None:
        started = time.monotonic()
        code = run(command, dict(os.environ, **{RUN: entry["run"], NAME: entry["name"]}))
        seconds = time.monotonic() - started
    else:
        numbers = measured(args.seconds, args.exit)
        if not numbers:
            print(f"ci-time: time not recorded: --seconds {args.seconds!r} --exit {args.exit!r}", file=sys.stderr)
            return
        seconds, code = numbers

    if record:
        try:
            if not folder:
                raise OSError("not in a git repository")
            line = json.dumps({**entry, "seconds": round(seconds, 2), "exit": code if code >= 0 else 128 - code,
                               "commit": commit}) + "\n"
            with open(os.path.join(folder, "ci-times.jsonl"), "a") as log:
                log.write(line)
        except OSError as error:
            print(f"ci-time: time not recorded: {error}", file=sys.stderr)
    if args.seconds is None:
        leave(code)


if __name__ == "__main__":
    main()
