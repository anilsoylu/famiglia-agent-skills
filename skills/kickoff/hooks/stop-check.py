#!/usr/bin/env python3
"""Stop hook that notices two kinds of early stop. Each finding is one JSON line in
~/.claude/hooks/famiglia/stop-observe.jsonl.

- empty-wait: the reply says something is still running or being waited for, but the session has no background task
  and no scheduled wakeup, so nothing will ever resume it. With --enforce the stop is blocked once and Claude is told.
- open work: a feature branch with uncommitted tracked changes or unpushed commits. Only logged, never blocked, because
  a pause in the middle of a task looks the same. Not logged when a background task or wakeup will resume the session,
  or when the reply ends on a question to the user: those stops are correct.

Any background task counts, so a dev server left running hides both findings.

Local git only, no network. Always exits 0, so a bug here never breaks the session.

It also reads the session's context size from the transcript. Past CONTEXT_WARN tokens it shows the user one line,
once per CONTEXT_STEP: /clear when the work is finished, finish and commit first when it is not. It never
suggests /compact: a summary loses context, while a commit and the plan note carry the work into a fresh session.

Usage (from ~/.claude/settings.json): python3 ~/.claude/hooks/famiglia/stop-check.py [--enforce]
       python3 stop-check.py --report   # counts by reason from the observe log
"""
import json, os, re, subprocess, sys, time
from collections import Counter
from pathlib import Path

LOG = Path.home() / ".claude" / "hooks" / "famiglia" / "stop-observe.jsonl"
CONTEXT_STATE = LOG.with_name("context-warned.json")
# A claim that work goes on by itself, in English or Turkish. Waiting for the user ("onayını bekliyorum") must not match.
WAITING = re.compile(
    r"\bstill (running|in progress)\b|\brunning in the background\b|\bwaiting (for|on) [^.\n]{1,60} to (finish|complete|end)\b"
    r"|arka planda[^.\n]{0,60}(çalışıyor|sürüyor|devam ediyor)|h[aâ]l[aâ] (çalışıyor|sürüyor)"
    r"|(bitmesini|sonucunu|sonuçlarını|raporunu|bulgularını) bekliyorum", re.I)
# "Nothing is still running", or a finished feature that "now runs in the background" ("artık arka planda çalışıyor").
NOT_WAITING = re.compile(r"\b(nothing|none|no)\b[^.\n]{0,40}\bstill (running|in progress)|\bartık arka planda", re.I)
ASKS = re.compile(r"\?[\s*_`)\"']*$")
CONTEXT_WARN, CONTEXT_STEP, TAIL_BYTES = 150_000, 50_000, 4 << 20


def git(cwd, *args):
    r = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, timeout=3)
    return r.stdout.strip() if r.returncode == 0 else ""


def unfinished(cwd):
    """(repo, branch, reason keys), or None when there is nothing to flag."""
    root = git(cwd, "rev-parse", "--show-toplevel")
    branch = root and git(root, "symbolic-ref", "--short", "HEAD")
    if not branch:
        return None
    default = git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD").removeprefix("origin/")
    if branch == default or not default and branch in ("main", "master"):
        return None
    keys = []
    if git(root, "-c", "core.fsmonitor=false", "status", "--porcelain", "--untracked-files=no"):
        keys.append("uncommitted")
    if git(root, "rev-parse", "--abbrev-ref", "@{upstream}"):
        ahead = git(root, "rev-list", "--count", "@{upstream}..HEAD")
        if ahead not in ("", "0"):
            keys.append("unpushed")
    elif not git(root, "config", f"branch.{branch}.merge"):  # an upstream that is gone was merged and deleted
        base = next((b for b in (f"origin/{default}", default, "origin/main", "origin/master", "main", "master")
                     if b and git(root, "rev-parse", "--verify", "-q", b)), None)
        ahead = base and git(root, "rev-list", "--count", f"{base}..HEAD")
        if ahead not in (None, "", "0"):
            keys.append("no-upstream")
    return (Path(root).name, branch, keys) if keys else None


def context_tokens(transcript):
    """Input tokens of the last assistant message in the transcript (its whole context), or 0."""
    with open(transcript, "rb") as f:
        f.seek(0, 2)
        f.seek(max(0, f.tell() - TAIL_BYTES))
        lines = f.read().decode(errors="replace").splitlines()
    for line in reversed(lines):
        if '"usage"' not in line:
            continue
        try:
            u = json.loads(line)["message"]["usage"]
        except (ValueError, KeyError, TypeError):
            continue
        if not isinstance(u, dict):
            continue
        total = sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        if total:  # synthetic and API-error messages carry all-zero usage
            return total
    return 0


def open_work(cwd):
    """True when the repo has uncommitted or untracked changes, on any branch."""
    root = git(cwd, "rev-parse", "--show-toplevel")
    return bool(root and git(root, "-c", "core.fsmonitor=false", "status", "--porcelain"))


def context_hint(data, has_open_work):
    """A one-line /clear suggestion the first time the context passes each step, else None."""
    transcript, session = data.get("transcript_path"), data.get("session_id", "?")
    tokens = context_tokens(transcript) if transcript else 0
    step = tokens // CONTEXT_STEP if tokens >= CONTEXT_WARN else 0
    try:
        warned = json.loads(CONTEXT_STATE.read_text())
    except (OSError, ValueError):
        warned = {}
    last = warned.pop(session, 0)  # re-inserted below, so the trim keeps the most recent sessions
    if step and step <= last:
        warned[session] = last
        return None
    if step:
        warned[session] = step  # below the threshold (after a compaction) the entry stays dropped, so warnings restart
    if step or last:
        CONTEXT_STATE.parent.mkdir(parents=True, exist_ok=True)
        tmp = CONTEXT_STATE.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps(dict(list(warned.items())[-200:])))
        os.replace(tmp, CONTEXT_STATE)
    if not step:
        return None
    k = f"{tokens // 1000}k"
    if has_open_work():  # git status only runs when a hint will show
        return f"Context is {k} tokens and work is unfinished: finish and commit it, then /clear and continue from the plan."
    return f"Context is {k} tokens: /clear before an unrelated task. Every message resends the whole context."


def report():
    try:
        lines = [line for line in LOG.read_text(errors="replace").splitlines() if line.strip()]
    except OSError:
        print(f"No observe log yet: {LOG}")
        return
    rows = []
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            rows.append(row)
    print(f"stops flagged: {len(rows)} ({LOG})")
    if len(rows) < len(lines):
        print(f"skipped {len(lines) - len(rows)} unreadable line(s)")
    for title, counts in (("by reason", Counter(k for r in rows for k in r.get("reason", "").split("+"))),
                          ("by repo", Counter(r.get("repo", "?") for r in rows))):
        print(f"{title}:")
        for name, n in counts.most_common():
            print(f"  {n:5}  {name}")


def main():
    if "--report" in sys.argv:
        return report()
    data = json.loads(sys.stdin.read())
    if data.get("stop_hook_active") or not data.get("cwd"):
        return
    found = unfinished(data["cwd"])
    message = data.get("last_assistant_message") or ""
    resumes = bool(data.get("background_tasks") or data.get("session_crons"))
    asks = bool(ASKS.search(message))
    # Older Claude Code versions send no `background_tasks`; without it an empty wait can't be told from a real one.
    tail = message[-400:]
    empty_wait = ("background_tasks" in data and not resumes and not asks
                  and bool(WAITING.search(tail)) and not NOT_WAITING.search(tail))
    out = {}
    try:
        hint = context_hint(data, lambda: bool(found) or open_work(data["cwd"]))
    except Exception:
        hint = None
    if hint:
        out["systemMessage"] = hint
    enforce = "--enforce" in sys.argv
    if empty_wait or found and not resumes and not asks:
        repo, branch, keys = found or (Path(git(data["cwd"], "rev-parse", "--show-toplevel") or data["cwd"]).name, "", [])
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a") as f:
            f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "session": data.get("session_id", "?")[:8],
                                "repo": repo, "branch": branch, "reason": "+".join(["empty-wait"] * empty_wait + keys),
                                "mode": "enforce" if enforce else "observe"}) + "\n")
    if empty_wait and enforce:
        out.update(decision="block", reason="Your reply says something is still running, but this session has no "
                   "background task or scheduled wakeup, so nothing will resume it. Check the real state now and go on. "
                   "If it runs outside this session (CI, a server, a store review), watch it with a background command, "
                   "or tell the user plainly that you won't be notified.")
    if out:
        print(json.dumps(out))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # never break the session; no output lets the stop happen
        pass
    sys.exit(0)
