#!/usr/bin/env python3
"""Tests for ci-audit.py: 30-day counts, hours and cost per runner, and cancelled runs. Uses a fake `gh`, no network.

Run: python3 test_ci_audit.py"""
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

SCRIPT = Path(__file__).with_name("ci-audit.py")

# Three workflows. FAKE_NOW keeps every call of one audit on one clock.
# - CI: 3000 PR runs in 30 days, of 90 s on a big runner and 30 s on a small one. The counter stops at 2500.
# - Deploy: 40 pushes of 10 minutes on a runner without a rate.
# - Nightly: 40 runs of 10 minutes on the same commit, the newest one cancelled.
FAKE_GH = r'''#!/usr/bin/env python3
import json, os, re, sys
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qs, urlsplit

with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(sys.argv[2] + "\n")
url = urlsplit(sys.argv[2])
query = {k: v[0] for k, v in parse_qs(url.query).items()}
now = datetime.fromisoformat(os.environ["FAKE_NOW"])
iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%SZ")
FLOWS = {"1": ("CI", "pull_request", 3000), "2": ("Deploy", "push", 40), "3": ("Nightly", "schedule", 40)}


def run(flow, i):
    name, event, _ = FLOWS[flow]
    start = now - timedelta(hours=i + 1)
    cancelled = flow == "1" and i % 2 == 1  # every second PR run is superseded after 5 seconds
    cancelled = cancelled or (flow == "3" and i == 0)
    length = 5 if cancelled else 90 if flow == "1" else 600
    return {"id": int(flow) * 1000 + i, "name": name, "event": event,
            "head_sha": "same" if flow == "3" else f"{flow}-{i}",
            "created_at": iso(start), "run_started_at": iso(start),
            "updated_at": iso(start + timedelta(seconds=length)),
            "conclusion": "cancelled" if cancelled else "success"}


def job(name, label, start, length, conclusion="success"):
    return {"name": name, "labels": [label], "created_at": iso(start), "started_at": iso(start),
            "completed_at": iso(start + timedelta(seconds=length)), "conclusion": conclusion, "steps": []}


if url.path.endswith("/actions/workflows"):
    flows = [{"id": int(k), "name": v[0], "path": f".github/workflows/{v[0].lower()}.yml", "state": "active"}
             for k, v in FLOWS.items()]
    out = {"total_count": len(flows), "workflows": flows if query.get("page", "1") == "1" else []}
elif url.path.endswith("/jobs"):
    run_id = int(re.search(r"runs/(\d+)/jobs", url.path)[1])
    flow, i = str(run_id // 1000), run_id % 1000
    start = datetime.fromisoformat(run(flow, i)["created_at"].replace("Z", "+00:00"))
    if flow == "3":
        jobs = [job("crawl", "big", start, 600)]
    elif flow == "2":
        jobs = [job("deploy", "mystery-runner", start, 600)]
    elif i % 2:
        jobs = [job("test", "big", start, 5, "cancelled")]
    else:
        jobs = [job("test", "big", start, 90), job("lint", "small", start, 30)]
    out = {"jobs": jobs}
else:
    found = re.search(r"/workflows/(\d+)/runs", url.path)
    flows = [found[1]] if found else list(FLOWS)
    flows = [f for f in flows if query.get("event", FLOWS[f][1]) == FLOWS[f][1]]
    total = sum(FLOWS[f][2] for f in flows)
    if ".." in query.get("created", ""):
        lo, hi = (datetime.fromisoformat(t.replace("Z", "+00:00")) for t in query["created"].split(".."))
        total = round(total * ((hi - lo).total_seconds() + 1) / (30 * 86400))
    size = int(query.get("per_page", 30))
    first = (int(query.get("page", 1)) - 1) * size
    listed = [run(f, i) for f in flows for i in range(40)]
    out = {"total_count": min(total, 2500), "workflow_runs": listed[first:first + size]}
print(json.dumps(out))
'''


def audit(*args):
    with tempfile.TemporaryDirectory() as tmp:
        gh = Path(tmp, "gh")
        gh.write_text(FAKE_GH.replace("#!/usr/bin/env python3", f"#!{sys.executable}", 1))
        gh.chmod(0o755)
        env = dict(os.environ, PATH=f"{tmp}{os.pathsep}{os.environ['PATH']}",
                   FAKE_LOG=str(Path(tmp, "log")),
                   FAKE_NOW=datetime.now(timezone.utc).replace(microsecond=0).isoformat())
        out = subprocess.run([sys.executable, str(SCRIPT), "--repo", "o/r", *args], env=env, capture_output=True,
                             text=True)
        assert out.returncode == 0, out.stderr
        audit.counting = Path(tmp, "log").read_text().count("created=")
        return out.stdout


audit.counting = 0


def main():
    failed = 0

    def check(name, ok, got=""):
        nonlocal failed
        failed += not ok
        print(("ok   " if ok else "FAIL ") + name + ("" if ok else f"\n{got}"))

    try:
        data = json.loads(audit("--json", "--rate", "big=0.01", "--rate", "small=0.002"))["last_30_days"]
        flows = {(f["workflow"], f["event"]): f for f in data}
    except (AssertionError, KeyError, TypeError) as error:
        check("--json has a last_30_days list and --rate is accepted", False, repr(error))
        flows = {}
    ci, deploy = flows.get(("CI", "pull_request"), {}), flows.get(("Deploy", "push"), {})
    check("counts runs past the API's 2500 limit", abs(ci.get("runs", 0) - 3000) <= 8, ci)
    check("counting a busy workflow takes few API calls", 40 < audit.counting <= 50, audit.counting)
    # Half the runs: 2 + 1 billed minutes. The cancelled half: 1 billed minute on the big runner.
    minutes = {k: round(v / max(ci.get("runs", 1), 1), 2) for k, v in ci.get("minutes_by_runner", {}).items()}
    check("splits billed minutes by runner, cancelled runs included", minutes == {"big": 1.5, "small": 0.5}, ci)
    per_run = ci.get("cost_usd", 0) / max(ci.get("runs", 1), 1)
    check("prices each runner at its own rate", abs(per_run - 0.016) < 1e-6, ci)
    check("covers workflows outside pull requests",
          deploy.get("runs") == 40 and round(deploy.get("runner_hours", 0), 1) == 6.7, deploy)
    check("a runner without a rate is reported, not priced at zero",
          deploy.get("cost_usd", 0) is None and deploy.get("no_rate") == ["mystery-runner"], deploy)
    report = audit()
    check("a cancelled run does not pull the result time down", "p50 90s" in report, report)
    check("the report lists every workflow and event",
          "| Deploy | push |" in report and "| CI | pull_request |" in report, report)
    nightly = audit("--event", "schedule")
    check("scheduled runs on one commit are timed one by one", "Result time: p50 10.0m, p95 10.0m" in nightly, nightly)
    check("no monthly number is stretched from a short sample", "per month" not in report, report)
    print(f"\n{failed} failed" if failed else "\nall passed")
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
