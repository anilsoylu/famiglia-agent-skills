#!/usr/bin/env python3
"""Audit GitHub Actions: where the last 30 days went, and what each job of one event spends its time on.

Reads the runs through `gh api` and prints a markdown report in two parts:
- Last 30 days: the 15 biggest workflow and event pairs, each with its number of runs, run time, runner hours, elapsed
  hours, billed minutes per runner label and cost. Runs are counted, not stretched from a short window. Hours and
  minutes are that count times the average of the newest runs, so they are estimates.
- One event in detail (default: pull_request), from the last N completed runs. Per job: waiting (job created until a
  runner starts it; this includes waiting on `needs` jobs), setup (checkout, toolchain, cache, install, post steps),
  running (everything else) and total. Plus the result time: first run created to last job completed, per commit
  for PRs and pushes, and per run for other events.

Local CI: when the clone has times recorded by ci-time.py, they come first, as counted runs and not as estimates. With
--local the report is only those, and GitHub isn't asked.

Cancelled runs count as cost. They don't count in run and result times, where they would look like fast runs.

Usage: python3 ci-audit.py [--repo owner/name] [--runs 150] [--event pull_request] [--workflow ci.yml]
                           [--rate LABEL=USD_PER_MINUTE ...] [--json]
       python3 ci-audit.py --local [--since 2026-12-20T14:00] [--until 2026-12-20T14:00] [--json]
"""
import argparse, functools, json, math, os, re, subprocess, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

SETUP = (r"^(set up job|complete job|post |initialize containers|stop containers|checkout|run actions/checkout"
         r"|set ?up |run actions/setup-|run .*/setup-|cache|restore|run actions/cache|install|run (bun|npm|pnpm|yarn)"
         r" (install|ci)|download artifact)")
DAYS = 30
SAMPLE = 30         # runs per workflow and event whose jobs are read for the 30-day estimate
TOP = 15            # workflow and event pairs that are counted and read in full, the biggest users of run time
SPLIT_AT = 2000     # GitHub's run count stops at a limit (2500 in December 2026): split the period before it
NO_RESULT = {"cancelled", "skipped", "action_required", "stale"}


def gh(path: str):
    for _ in range(3):  # network blips only; the audit itself never hides a failure
        out = subprocess.run(["gh", "api", path], capture_output=True, text=True)
        if not out.returncode:
            return json.loads(out.stdout)
    sys.exit(f"gh api {path} failed: {out.stderr.strip()}")


def ts(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")) if value else None


def secs(start, end):
    return (ts(end) - ts(start)).total_seconds() if start and end else None


def pct(values, p):
    if not values:
        return None
    ordered = sorted(values)
    return ordered[max(0, math.ceil(p / 100 * len(ordered)) - 1)]


def fmt(value):
    if value is None:
        return "-"
    return f"{value:.0f}s" if value < 120 else f"{value / 60:.1f}m"


def runs_path(repo, workflow):
    return f"repos/{repo}/actions/workflows/{workflow}/runs" if workflow else f"repos/{repo}/actions/runs"


def runs(repo, n, event, workflow):
    base = runs_path(repo, workflow)
    found, page = [], 1
    while len(found) < n:
        batch = gh(f"{base}?status=completed&per_page=100&page={page}" + (f"&event={event}" if event else ""))
        found += batch.get("workflow_runs", [])
        if len(batch.get("workflow_runs", [])) < 100:
            break
        page += 1
    return found[:n]


@functools.lru_cache(maxsize=None)
def jobs(repo, run_id):
    return gh(f"repos/{repo}/actions/runs/{run_id}/jobs?per_page=100").get("jobs", [])


def result_key(run):
    """What one result time covers: all runs of a commit on a PR or push, otherwise one run (a schedule can run on the
    same commit for days)."""
    return (run["event"], run["head_sha"]) if run["event"] in ("pull_request", "push") else run["id"]


def billed(job):
    """Whole minutes, as GitHub bills them; 0 for a job that never ran."""
    total = secs(job.get("started_at"), job.get("completed_at"))
    return math.ceil(total / 60) if total and total > 0 and job.get("conclusion") != "skipped" else 0


def count_runs(repo, groups, pool):
    """Completed runs in the last 30 days for each (workflow id, event), splitting any period too big to be counted."""
    now = datetime.now(timezone.utc).replace(microsecond=0)
    counts, todo = defaultdict(int), [(g, now - timedelta(days=DAYS) + timedelta(seconds=1), now) for g in groups]

    def count(item):
        (workflow, event), lo, hi = item
        return gh(f"{runs_path(repo, workflow)}?status=completed&event={event}&per_page=1"
                  f"&created={lo:%Y-%m-%dT%H:%M:%SZ}..{hi:%Y-%m-%dT%H:%M:%SZ}")["total_count"]

    while todo:
        split = []
        for item, n in zip(todo, pool.map(count, todo)):
            group, lo, hi = item
            if n >= SPLIT_AT and hi - lo > timedelta(minutes=10):
                # The month goes into parts of under a day, so that few need a second, smaller split.
                parts = 40 if hi - lo > timedelta(days=10) else 8
                step = timedelta(seconds=math.ceil(((hi - lo).total_seconds() + 1) / parts))
                split += [(group, lo + i * step, min(hi, lo + (i + 1) * step - timedelta(seconds=1)))
                          for i in range(parts)]
            else:
                counts[group] += n
        todo = split
    return counts


def last_30_days(repo, workflow, rates, pool):
    """The TOP workflow and event pairs, biggest user of runner time first, plus how many pairs were left out."""
    if workflow:
        flows = [gh(f"repos/{repo}/actions/workflows/{workflow}")]
    else:
        flows, page = [], 1
        while batch := gh(f"repos/{repo}/actions/workflows?per_page=100&page={page}")["workflows"]:
            flows, page = flows + batch, page + 1
    now = datetime.now(timezone.utc)
    since = now - timedelta(days=DAYS)
    groups, names = defaultdict(list), {f["id"]: f["name"] for f in flows}
    for flow, found in zip(flows, pool.map(lambda f: runs(repo, 100, "", f["id"]), flows)):
        for run in found:
            if ts(run["created_at"]) >= since:
                groups[flow["id"], run["event"]].append(run)
    times = {group: [secs(r.get("run_started_at") or r["created_at"], r["updated_at"]) for r in found
                     if r["conclusion"] not in NO_RESULT] for group, found in groups.items()}
    # Counting is slow in a busy repo: rank by run time per second since the oldest listed run, then count the top.
    ranked = sorted(groups, key=lambda group: -sum(times[group])
                    / max((now - min(ts(r["created_at"]) for r in groups[group])).total_seconds(), 1))
    groups = {group: groups[group] for group in ranked[:TOP]}
    counts = count_runs(repo, groups, pool)
    sampled = [(group, run) for group, found in groups.items() for run in found[:SAMPLE]
               if run["conclusion"] != "skipped"]
    job_lists = defaultdict(list)
    for (group, _), job_list in zip(sampled, pool.map(lambda item: jobs(repo, item[1]["id"]), sampled)):
        job_lists[group].append(job_list)

    result = []
    for group, found in groups.items():
        scale = counts[group] / len(found[:SAMPLE])
        minutes, busy = defaultdict(float), 0
        for job in (job for job_list in job_lists[group] for job in job_list if billed(job)):
            minutes[",".join(job.get("labels") or []) or "unknown"] += billed(job) * scale
            busy += secs(job["started_at"], job["completed_at"]) * scale
        no_rate = sorted(set(minutes) - set(rates))
        result.append({
            "workflow": names[group[0]], "event": group[1], "runs": counts[group], "sampled": len(found[:SAMPLE]),
            "run_p50_s": pct(times[group], 50), "run_p95_s": pct(times[group], 95), "runner_hours": busy / 3600,
            "elapsed_hours": sum(times[group]) / len(found) * counts[group] / 3600,
            "minutes_by_runner": dict(minutes), "no_rate": no_rate,
            "cost_usd": None if no_rate else sum(m * rates[label] for label, m in minutes.items())})
    return sorted(result, key=lambda f: -f["runner_hours"]), len(ranked[TOP:])


def by_size(minutes):
    return ", ".join(f"{label}: {m:.0f}" for label, m in sorted(minutes.items(), key=lambda x: -x[1]))


def print_30_days(flows, rest, rates):
    print(f"## Last {DAYS} days\n")
    print("| workflow | event | runs | run time p50/p95 | runner hours (est.) | elapsed hours (est.) "
          "| billed minutes by runner (est.) | cost (est.) |")
    print("|---|---|---|---|---|---|---|---|")
    by_label = defaultdict(float)
    for f in flows:
        if not f["runner_hours"]:
            continue
        for label, minutes in f["minutes_by_runner"].items():
            by_label[label] += minutes
        labels = by_size(f["minutes_by_runner"])
        cost = "no rate" if f["cost_usd"] is None else f"${f['cost_usd']:.2f}"
        print(f"| {f['workflow']} | {f['event']} | {f['runs']} | {fmt(f['run_p50_s'])} / {fmt(f['run_p95_s'])} "
              f"| {f['runner_hours']:.1f} | {f['elapsed_hours']:.1f} | {labels} | {cost} |")
    if rest:
        print(f"\n{rest} smaller workflow and event pairs are left out, so totals are too low.")
    print(f"\nEstimates: counted runs × the average of up to {SAMPLE} newest runs of that workflow and event. An event"
          " that is missing from a workflow's newest 100 runs is not listed, and earlier attempts of a re-run"
          " and jobs past the first 100 of a run are not counted.")
    print("Elapsed hours are run time summed over all runs: how long people wait for results. Runner hours are what you"
          " pay for. Running jobs in parallel lowers the first and can raise the second.")
    print("Minutes by runner: " + by_size(by_label))
    missing = sorted(set(by_label) - set(rates))
    if missing:
        print("No cost for: " + "; ".join(missing) + ". Pass --rate 'LABEL=USD_PER_MINUTE' from the vendor's current"
              " pricing page. Standard GitHub runners are free on public repos (rate 0).")
    print()


def local_log():
    """Path of the times ci-time.py recorded in this clone, or None."""
    out = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True,
                         text=True)
    path = os.path.join(out.stdout.strip(), "ci-times.jsonl")
    return path if not out.returncode and os.path.isfile(path) else None


def local_times(path, since, until):
    """Recorded local runs and their jobs. Times come from passed runs only: a failed run often stops early."""
    entries, broken = [], 0
    with open(path) as log:
        for line in log:
            try:
                entry = json.loads(line)
                entries.append({key: entry[key] for key in ("run", "name", "job", "seconds", "exit")}
                               | {"start": ts(entry["start"])})
            except (ValueError, KeyError, TypeError):
                broken += 1
    if broken:
        print(f"{broken} unreadable line{'s' if broken > 1 else ''} in {path} skipped", file=sys.stderr)
    # A job counts with its run, so a run that spans the boundary isn't split and one that never finished is left out.
    chosen = {e["run"] for e in entries if not e["job"] and since <= e["start"] < until}
    groups = defaultdict(list)
    for entry in entries:
        if entry["run"] in chosen:
            groups[entry["name"], entry["job"]].append(entry)
    result = {"since": since.isoformat(), "until": until.isoformat(), "runs": [], "jobs": []}
    for (name, job), found in groups.items():
        passed = [e["seconds"] for e in found if e["exit"] == 0]
        result["jobs" if job else "runs"].append({
            "name": name, **({"job": job} if job else {}), "count": len(found), "failed": len(found) - len(passed),
            "run_p50_s": pct(passed, 50), "run_p95_s": pct(passed, 95),
            "elapsed_hours": sum(e["seconds"] for e in found) / 3600})
    for rows in (result["runs"], result["jobs"]):
        rows.sort(key=lambda row: -(row["run_p50_s"] or 0))
    return result


def p50_p95(row):
    return " / ".join(f"{v:.1f}s" if v is not None and v < 10 else fmt(v) for v in (row["run_p50_s"], row["run_p95_s"]))


def print_local(local):
    print(f"## Local CI, {local['since'][:16]} to {local['until'][:16]} UTC\n")
    if not local["runs"]:
        print("No finished runs in this period.\n")
        return
    print("| command | runs | failed | run time p50/p95 | elapsed hours |")
    print("|---|---|---|---|---|")
    for r in local["runs"]:
        print(f"| {r['name']} | {r['count']} | {r['failed']} | {p50_p95(r)} | {r['elapsed_hours']:.2f} |")
    if local["jobs"]:
        print("\n| job | runs | time p50/p95 |")
        print("|---|---|---|")
        for j in local["jobs"]:
            print(f"| {j['name']} / {j['job']} | {j['count']} | {p50_p95(j)} |")
    print("\nMeasured on this clone's machine. Run times are from passed runs; hours include failed ones. When a run"
          " takes much longer than its slowest job, look at setup and at jobs that wait for each other.\n")


def moment(value):
    """An ISO date or time; without a time zone it is this machine's."""
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def rate(value):
    label, _, usd = value.rpartition("=")
    if not label:
        raise argparse.ArgumentTypeError("use LABEL=USD_PER_MINUTE")
    return label, float(usd)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", help="owner/name (default: the current repo)")
    ap.add_argument("--runs", type=int, default=150)
    ap.add_argument("--event", default="pull_request", help="run event filter; '' for all events")
    ap.add_argument("--workflow", help="workflow file name or id, e.g. ci.yml")
    ap.add_argument("--setup-pattern", default=SETUP, help="regex (case-insensitive) for setup step names")
    ap.add_argument("--rate", type=rate, action="append", default=[], metavar="LABEL=USD",
                    help="price per minute of a runner label, from the vendor's current pricing page; repeatable")
    ap.add_argument("--json", action="store_true", help="print the 30-day list and the raw per-job numbers as JSON")
    ap.add_argument("--local", action="store_true", help="report only the local CI times recorded by ci-time.py")
    ap.add_argument("--since", type=moment, help=f"local runs from this ISO time on (default: {DAYS} days ago)")
    ap.add_argument("--until", type=moment, help="local runs before this ISO time (default: now)")
    args = ap.parse_args()
    if (args.since or args.until) and not args.local:
        ap.error("--since and --until need --local")

    # Recorded times belong to this clone, so they say nothing about another repo passed with --repo.
    path, local = None if args.repo and not args.local else local_log(), None
    if path:
        now = datetime.now(timezone.utc)
        # A record can start in the same second as this report.
        local = local_times(path, args.since or now - timedelta(days=DAYS), args.until or now + timedelta(seconds=1))
    if args.local and not local:
        sys.exit("No local CI times in this clone. Run local CI through ci-time.py first; its --help shows how.")

    repo = None if args.local else args.repo or subprocess.run(
        ["gh", "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"],
        capture_output=True, text=True).stdout.strip()
    if not repo and local:
        if not args.local:
            print("No GitHub repo found: this report has only the local runs.", file=sys.stderr)
        if args.json:
            print(json.dumps({"local": local}, indent=2))
        else:
            print_local(local)
        return
    if not repo:
        sys.exit("No repo: pass --repo owner/name, or run inside a clone with a GitHub remote after `gh auth login`.")
    setup_re = re.compile(args.setup_pattern, re.I)

    with ThreadPoolExecutor(12) as pool:
        flows, rest = last_30_days(repo, args.workflow, dict(args.rate), pool)
        run_list = runs(repo, args.runs, args.event, args.workflow)
        job_lists = list(pool.map(lambda r: jobs(repo, r["id"]), run_list))
    if not flows and not run_list and not local:
        sys.exit(f"No completed runs for {repo}. There is no history to audit.")

    per_job = defaultdict(lambda: defaultdict(list))
    spans = defaultdict(lambda: [None, None])
    superseded = set()
    for run, job_list in zip(run_list, job_lists):
        result = result_key(run)
        if run["conclusion"] == "cancelled":
            superseded.add(result)
        for job in job_list:
            total = secs(job.get("started_at"), job.get("completed_at"))
            if not total or total <= 0 or job.get("conclusion") in ("skipped", "cancelled"):
                continue
            setup = sum(secs(s.get("started_at"), s.get("completed_at")) or 0
                        for s in job.get("steps", []) if setup_re.search(s["name"]))
            key = f"{run['name']} / {job['name']}"
            numbers = per_job[key]
            numbers["waiting"].append(max(0.0, secs(job.get("created_at") or run["created_at"], job["started_at"])))
            numbers["setup"].append(min(setup, total))
            numbers["running"].append(max(0.0, total - setup))
            numbers["total"].append(numbers["waiting"][-1] + total)
            first, last = spans[result]
            spans[result] = [min(filter(None, [first, ts(run["created_at"])])),
                             max(filter(None, [last, ts(job["completed_at"])]))]

    if args.json:
        numbers = {name: dict(n) for name, n in per_job.items()}
        print(json.dumps({"last_30_days": flows, "left_out": rest, "jobs": numbers, "local": local}, indent=2))
        return

    print(f"# CI audit: {repo}\n")
    if local:
        print_local(local)
    if not flows and not run_list:
        print("No GitHub Actions runs.")
        return
    print_30_days(flows, rest, dict(args.rate))
    print(f"## Jobs for event {args.event or 'any'}\n")
    if not per_job:
        print("No completed runs with jobs for this event. Pass --event push, or --event '' for all events.")
        return
    created = [ts(r["created_at"]) for r in run_list]
    results = [(last - first).total_seconds() for result, (first, last) in spans.items()
               if first and last and result not in superseded]

    print(f"{len(run_list)} runs (event={args.event or 'any'}), {min(created):%Y-%m-%d} to {max(created):%Y-%m-%d}, "
          f"{len({result_key(r) for r in run_list})} results (one per commit for PRs and pushes, one per run for other"
          f" events). The result time leaves out {len(superseded)} results with a cancelled run.\n")
    label = "PR result" if args.event == "pull_request" else "Result"
    print(f"{label} time: p50 {fmt(pct(results, 50))}, p95 {fmt(pct(results, 95))}\n")
    print("| job | runs | waiting p50/p95 | setup p50/p95 | running p50/p95 | total p50/p95 |")
    print("|---|---|---|---|---|---|")
    order = sorted(per_job.items(), key=lambda kv: -(pct(kv[1]["total"], 95) or 0))
    for name, n in order:
        cells = " | ".join(f"{fmt(pct(n[b], 50))} / {fmt(pct(n[b], 95))}"
                           for b in ("waiting", "setup", "running", "total"))
        print(f"| {name} | {len(n['total'])} | {cells} |")
    buckets = ("waiting", "setup", "running")
    slow_name, slow = max(per_job.items(), key=lambda kv: pct(kv[1]["total"], 50) or 0)
    slow_b = max(buckets, key=lambda b: pct(slow[b], 50) or 0)
    sums = {b: sum(pct(n[b], 50) or 0 for n in per_job.values()) for b in buckets}
    cost_b = max(sums, key=sums.get)
    print("\nWaiting includes time spent on `needs` jobs: a long wait on a job with `needs` is a shape problem, not a"
          " runner problem.")
    print(f"Time: the slowest job by p50 is '{slow_name}', and its biggest bucket is {slow_b}"
          f" ({fmt(pct(slow[slow_b], 50))}).")
    print(f"Cost: summed over all jobs, the biggest bucket is {cost_b} ({fmt(sums[cost_b])} per run at p50).")


if __name__ == "__main__":
    main()
