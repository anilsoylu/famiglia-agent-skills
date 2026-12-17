#!/usr/bin/env python3
"""Report per-skill usage and context cost from Claude Code session transcripts (~/.claude/projects/**/*.jsonl,
subagent transcripts included). No hooks needed. Prints a markdown table, or with --json the per-call events (ids,
numbers and skill names only, no text), so dumps from several machines can be combined with --events.

A call is `user` when the user typed /skill (a slash command followed by the skill load) or wrote /skill in the prompt
that started the turn. It is `agent` when the model picked the skill through the Skill tool on its own; calls inside
subagent transcripts are always `agent`. `tokens` is the growth in total input tokens (input + cache creation + cache
read) from the assistant message before the skill loaded to the first one after it.

Subagent spawns are counted too: each `Agent` (or legacy `Task`) tool call is one event with its `subagent_type`
(`general-purpose` when missing). The report lists them after the skills and marks roster agents (the files in
skills/kickoff/references/agents/ plus reviewer) with no spawns. In --json dumps a spawn event has `agent` and `id`
instead of `skill`.

--weekly prints per-week token totals instead: calls, output tokens, cache writes and re-reads, re-reads per output
token, output share per model and per subagent type, and inside a git repo the week's cloud and local commits. Each
model call counts once by `message.id|requestId`.
"""
import argparse, hashlib, json, re, statistics, subprocess, time
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMAND = re.compile(r"<command-name>/?([^<]+)</command-name>")
SKILL_LOAD = "Base directory for this skill"
ERROR_WINDOW = 5  # tool calls after the skill whose errors count against it


def short(name: str) -> str:
    """Drop a plugin namespace: `plugin:skill` -> `skill`."""
    return name.rsplit(":", 1)[-1].strip()


def total_input(usage: dict) -> int:
    return sum(usage.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))


def prompt_text(content) -> str | None:
    """Text of a user message, None when it carries tool results."""
    if isinstance(content, str):
        return content
    blocks = [c for c in content or [] if isinstance(c, dict)]
    if any(c.get("type") == "tool_result" for c in blocks):
        return None
    return " ".join(c.get("text", "") for c in blocks)


def scan(path: Path, project: str, since: str) -> list[dict]:
    """Return the skill-call events of one transcript file, streamed line by line."""
    events, spawns, watching, watched, skill_calls = [], [], [], defaultdict(list), {}
    last = (None, None)  # (message id, total input) of the latest assistant message
    prompt, command, subagent = "", None, path.parent.name == "subagents"

    def add(d: dict, skill: str, source: str, model):
        ev = {"session": d.get("sessionId"), "timestamp": d.get("timestamp"), "skill": skill, "source": source,
              "model": model, "project": project, "tokens": None, "errors": 0,
              "_before": last[1], "_trigger": last[0], "_after": None, "_seen": 0}
        events.append(ev)
        watching.append(ev)
        return ev

    with path.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if '"type":"assistant"' in line:
                d = json.loads(line)
                msg = d.get("message") or {}
                if d.get("type") != "assistant" or not msg.get("usage") or msg.get("model") == "<synthetic>":
                    continue
                if msg.get("id") != last[0]:
                    last = (msg.get("id"), total_input(msg["usage"]))
                    for ev in watching:
                        if ev["_after"] is None and ev["_trigger"] != last[0]:
                            ev["_after"], ev["model"] = last[1], ev["model"] or msg.get("model")
                for c in msg.get("content") or []:
                    if not isinstance(c, dict) or c.get("type") != "tool_use":
                        continue
                    for ev in watching:
                        if ev["_trigger"] != last[0] and ev["_seen"] < ERROR_WINDOW:
                            ev["_seen"] += 1
                            watched[c.get("id")].append(ev)
                    if c.get("name") in ("Agent", "Task") and d.get("timestamp", "") >= since:
                        spawns.append({"session": d.get("sessionId"), "timestamp": d.get("timestamp"), "id": c.get("id"),
                                       "agent": (c.get("input") or {}).get("subagent_type") or "general-purpose",
                                       "project": project})
                    if c.get("name") == "Skill" and d.get("timestamp", "") >= since:
                        skill = short(str((c.get("input") or {}).get("skill", "")))
                        typed = not subagent and re.search(rf"(?<![\w/])/([\w-]+:)?{re.escape(skill)}(?![\w-])", prompt)
                        skill_calls[c.get("id")] = add(d, skill, "user" if typed else "agent", msg.get("model"))
                watching = [ev for ev in watching if ev["_after"] is None or ev["_seen"] < ERROR_WINDOW]
                continue
            # User lines: only command, skill-load, error and prompt lines matter; skip plain tool results unparsed.
            if '"type":"user"' not in line or ("tool_result" in line and '"is_error":true' not in line):
                continue
            d = json.loads(line)
            if d.get("type") != "user":
                continue
            content = (d.get("message") or {}).get("content")
            for c in content if isinstance(content, list) else ():
                if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("is_error"):
                    if c.get("tool_use_id") in skill_calls:
                        skill_calls[c["tool_use_id"]]["failed"] = True
                    for ev in watched.get(c.get("tool_use_id"), ()):
                        ev["errors"] += 1
            text = prompt_text(content)
            if text is None:
                continue
            if d.get("isMeta"):
                if command and SKILL_LOAD in text and not d.get("sourceToolUseID") and d.get("timestamp", "") >= since:
                    add(d, command, "user", None)
                    command = None
                continue
            m = COMMAND.search(text)
            command, prompt = (short(m.group(1)) if m else None), text
    for ev in events:
        before, after = ev.pop("_before"), ev.pop("_after")
        if before is not None and after is not None:
            ev["tokens"] = after - before
        del ev["_trigger"], ev["_seen"]
    return [ev for ev in events if not ev.pop("failed", False)] + spawns


def read_transcripts(root: Path, since: str) -> list[dict]:
    cutoff = datetime.fromisoformat(since).replace(tzinfo=timezone.utc).timestamp() if since else 0
    events = []
    for project_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        project = hashlib.sha256(project_dir.name.encode()).hexdigest()[:12]
        for path in sorted(project_dir.glob("*.jsonl")) + sorted(project_dir.glob("*/subagents/*.jsonl")):
            if path.exists() and path.stat().st_mtime >= cutoff:
                events += scan(path, project, since)
    return events


def median(values: list) -> str:
    values = [v for v in values if v is not None]
    return f"{statistics.median(values):,.0f}" if values else "-"


def report_agents(spawns: list[dict]) -> None:
    roster = {p.stem for p in (ROOT / "skills/kickoff/references/agents").glob("*.md")} | {"reviewer"}
    counts = Counter(e["agent"] for e in spawns)
    print("\n| agent | spawns | sessions | roster |\n|---|---:|---:|---|")
    for agent in sorted(counts.keys() | roster, key=lambda a: (-counts[a], a)):
        sessions = len({e["session"] for e in spawns if e["agent"] == agent})
        print(f"| {agent} | {counts[agent]} | {sessions} | {'yes, unused' if agent in roster and not counts[agent] else 'yes' if agent in roster else '-'} |")


def report(events: list[dict]) -> None:
    by_skill, session_skills = defaultdict(list), defaultdict(set)
    spawns = [e for e in events if "agent" in e]
    events = [e for e in events if "skill" in e]
    for ev in events:
        by_skill[ev["skill"]].append(ev)
        session_skills[ev["session"]].add(ev["skill"])
    print("| skill | calls | user | agent | sessions | projects | days | retained | ctx tokens (median) "
          "| errors/call | co-used with | models |")
    print("|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---|")
    for skill, evs in sorted(by_skill.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        sessions = {e["session"] for e in evs}
        days = {e["timestamp"][:10] for e in evs}
        co = Counter(s for sid in sessions for s in session_skills[sid] if s != skill)
        user = sum(e["source"] == "user" for e in evs)
        print(f"| {skill} | {len(evs)} | {user} | {len(evs) - user} | {len(sessions)} "
              f"| {len({e['project'] for e in evs})} | {len(days)} | {'yes' if len(days) >= 3 else 'no'} "
              f"| {median([e['tokens'] for e in evs])} | {sum(e['errors'] for e in evs) / len(evs):.2f} "
              f"| {', '.join(s for s, _ in co.most_common(3)) or '-'} "
              f"| {', '.join(sorted({e['model'] for e in evs if e['model']})) or '-'} |")
    ours = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))
    never = [s for s in ours if s not in by_skill]
    print(f"\nNever triggered ({len(never)} of {len(ours)} skills in skills/): {', '.join(never) or 'none'}")
    report_agents(spawns)


def weekly(root: Path, since: str, project: str = "", week_start: int = 0) -> dict:
    """Per-week token totals from the assistant calls of every transcript (main and subagent), each call once."""
    cutoff = datetime.fromisoformat(since).replace(tzinfo=timezone.utc).timestamp() if since else 0
    weeks, seen = defaultdict(lambda: {"calls": 0, "out": 0, "write": 0, "reread": 0,
                                       "models": Counter(), "agents": Counter()}), set()
    for project_dir in sorted(p for p in root.iterdir() if p.is_dir() and project.lower() in p.name.lower()):
        for path in sorted(project_dir.glob("*.jsonl")) + sorted(project_dir.glob("*/subagents/*.jsonl")):
            if not path.exists() or path.stat().st_mtime < cutoff:
                continue
            agent = "main"
            if path.parent.name == "subagents":
                try:
                    agent = json.loads(path.with_suffix(".meta.json").read_text()).get("agentType") or "general-purpose"
                except (OSError, ValueError):
                    agent = "general-purpose"
            with path.open(encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if '"type":"assistant"' not in line:
                        continue
                    d = json.loads(line)
                    msg = d.get("message") or {}
                    usage, ts = msg.get("usage"), d.get("timestamp") or ""
                    key = f"{msg.get('id')}|{d.get('requestId')}"
                    if d.get("type") != "assistant" or not usage or msg.get("model") == "<synthetic>" \
                            or ts < since or key in seen:
                        continue
                    seen.add(key)
                    day = datetime.fromisoformat(ts[:10])
                    w = weeks[(day - timedelta(days=(day.weekday() - week_start) % 7)).strftime("%Y-%m-%d")]
                    out = usage.get("output_tokens") or 0
                    w["calls"] += 1
                    w["out"] += out
                    w["write"] += usage.get("cache_creation_input_tokens") or 0
                    w["reread"] += usage.get("cache_read_input_tokens") or 0
                    w["models"][str(msg.get("model")).removeprefix("claude-")] += out
                    w["agents"][agent] += out
    return dict(sorted(weeks.items()))


def git_commits(week_start: int) -> dict | None:
    """{week: (cloud, local)} of non-merge commits in the current repo, None outside one."""
    try:
        log = subprocess.run(["git", "log", "--no-merges", "--format=%cI %ce"], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    commits = defaultdict(lambda: [0, 0])
    for line in log.splitlines():
        when, email = line.split(" ", 1)
        day = datetime.fromisoformat(when).astimezone(timezone.utc).replace(tzinfo=None)
        commits[(day - timedelta(days=(day.weekday() - week_start) % 7)).strftime("%Y-%m-%d")][email != "noreply@anthropic.com"] += 1
    return commits


def share(counts: Counter) -> str:
    total = sum(counts.values())
    return ", ".join(f"{k} {v * 100 // total}%" for k, v in counts.most_common()) if total else "-"


def report_weekly(weeks: dict, commits: dict | None = None) -> None:
    git = ("| cloud commits | local commits | re-reads/local commit " if commits is not None else "")
    print("| week | calls | output | cache writes | cache re-reads | re-reads/output | models | agents " + git + "|")
    print("|---|---:|---:|---:|---:|---:|---|---|" + ("---:|---:|---:|" if git else ""))
    for week, w in weeks.items():
        row = (f"| {week} | {w['calls']:,} | {w['out']:,} | {w['write']:,} | {w['reread']:,} "
               f"| {w['reread'] / w['out']:.0f} | {share(w['models'])} | {share(w['agents'])} " if w["out"] else
               f"| {week} | {w['calls']:,} | 0 | {w['write']:,} | {w['reread']:,} | - | - | - ")
        if commits is not None:
            cloud, local = commits.get(week, (0, 0))
            per_commit = f"{w['reread'] // local:,}" if local else "-"
            row += f"| {cloud} | {local} | {per_commit} "
        print(row + "|")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--days", type=int, default=28, help="window in days, 0 for all history (default 28)")
    ap.add_argument("--root", type=Path, default=Path.home() / ".claude" / "projects", help="transcript folder")
    ap.add_argument("--json", action="store_true", help="dump per-call events instead of the table")
    ap.add_argument("--weekly", action="store_true", help="per-week token report instead of the skill table")
    ap.add_argument("--project", default="", help="with --weekly: project directory name substring")
    ap.add_argument("--week-start", type=int, default=0, choices=range(7), help="with --weekly: first weekday, 0=Monday")
    ap.add_argument("--events", nargs="+", type=Path, metavar="FILE", help="aggregate --json dumps, skip transcripts")
    args = ap.parse_args()
    since = ((datetime.now(timezone.utc) - timedelta(days=args.days)).strftime("%Y-%m-%dT%H:%M:%S")
             if args.days else "")
    start = time.monotonic()
    if args.weekly:
        report_weekly(weekly(args.root, since, args.project, args.week_start), git_commits(args.week_start))
        print(f"\nwindow {args.days or 'all'} days, {time.monotonic() - start:.1f}s")
        return
    if args.events:
        events = [e for f in args.events for e in json.loads(f.read_text()) if e["timestamp"] >= since]
    else:
        events = read_transcripts(args.root, since)
    # Resumed sessions and overlapping dumps repeat the same call; count it once.
    events = list({(e["session"], e["timestamp"], e.get("skill"), e.get("id")): e for e in events}.values())
    if args.json:
        print(json.dumps(events, indent=1))
        return
    report(events)
    print(f"\n{sum('skill' in e for e in events)} skill calls, {sum('agent' in e for e in events)} spawns, "
          f"{len({e['session'] for e in events})} sessions, "
          f"window {args.days or 'all'} days, {time.monotonic() - start:.1f}s")


if __name__ == "__main__":
    main()
