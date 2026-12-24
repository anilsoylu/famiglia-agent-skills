#!/usr/bin/env python3
"""Tests for ci-time.py and for ci-audit.py --local, in throwaway git repositories. No network.

Run: python3 test_ci_time.py"""
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).parent
TIME, AUDIT = str(HERE / "ci-time.py"), str(HERE / "ci-audit.py")
ENV = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "CI_TIME_"))}
ENV.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", TIMER=f"{sys.executable} {TIME}")


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x")
        self.log = self.repo / ".git" / "ci-times.jsonl"

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, env=ENV, check=True, capture_output=True)

    def call(self, script, *args, cwd=None, env=ENV):
        return subprocess.run([sys.executable, script, *args], cwd=cwd or self.repo, env=env, capture_output=True,
                              text=True)

    def entries(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []


class Timer(Base):
    def test_keeps_output_and_exit_code_and_never_stores_the_command(self):
        out = self.call(TIME, "--", "sh", "-c", "echo hello; echo SECRET_TOKEN >&2; exit 3")
        self.assertEqual((out.returncode, out.stdout, out.stderr), (3, "hello\n", "SECRET_TOKEN\n"))
        (entry,) = self.entries()
        self.assertEqual((entry["name"], entry["job"], entry["exit"], len(entry["commit"])), ("ci", None, 3, 40))
        self.assertNotIn("SECRET_TOKEN", self.log.read_text())

    def test_jobs_belong_to_their_run(self):
        script = ("$TIMER --job lint -- true & $TIMER --job test -- false & "
                  "$TIMER --job build --seconds 7.5 --exit 1; wait")
        self.assertEqual(self.call(TIME, "--name", "gate", "--", "sh", "-c", script).returncode, 0)
        entries = self.entries()
        self.assertEqual({(e["name"], e["job"], e["exit"]) for e in entries},
                         {("gate", "lint", 0), ("gate", "test", 1), ("gate", "build", 1), ("gate", None, 0)})
        self.assertEqual(len({e["run"] for e in entries}), 1)
        self.assertEqual([e["seconds"] for e in entries if e["job"] == "build"], [7.5])

    def test_a_wrapped_run_inside_a_run_is_recorded_once(self):
        self.call(TIME, "--", "sh", "-c", "$TIMER -- sh -c '$TIMER --job lint -- true'")
        self.assertEqual([e["job"] for e in self.entries()], ["lint", None])

    def test_a_job_outside_a_run_is_not_recorded(self):
        self.assertEqual(self.call(TIME, "--job", "lint", "--", "true").returncode, 0)
        self.assertEqual(self.entries(), [])

    def test_worktrees_share_the_log(self):
        self.git("worktree", "add", "-q", str(self.tmp / "tree"))
        self.call(TIME, "--", "true", cwd=self.tmp / "tree")
        self.assertEqual(len(self.entries()), 1)

    def test_a_failed_record_does_not_fail_the_command(self):
        self.log.mkdir()
        out = self.call(TIME, "--", "sh", "-c", "exit 0")
        self.assertEqual(out.returncode, 0)
        self.assertIn("time not recorded", out.stderr)
        outside = self.call(TIME, "--", "sh", "-c", "exit 5", cwd=self.tmp)
        self.assertEqual(outside.returncode, 5)

    def test_bad_usage_and_a_missing_command(self):
        self.assertEqual(self.call(TIME).returncode, 2)
        self.assertEqual(self.call(TIME, "--seconds", "3").returncode, 2)
        self.assertEqual(self.call(TIME, "--", "no-such-command-xyz").returncode, 127)

    def signalled(self, script, send):
        """Exit status of a bash script after `send(process)`, once the script has printed its first line."""
        # A shell ignores Ctrl-C for its background jobs, and children inherit that. Undo it, so the test works there too.
        reset = lambda: [signal.signal(s, signal.SIG_DFL) for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)]
        process = subprocess.Popen(["bash", "-c", script], cwd=self.repo, env=ENV, stdout=subprocess.PIPE, text=True,
                                   start_new_session=True, preexec_fn=reset)
        self.addCleanup(process.stdout.close)
        process.stdout.readline()
        time.sleep(0.2)
        send(process)
        return process.wait(timeout=10)

    def test_ctrl_c_stops_the_whole_script_and_is_recorded(self):
        script = """$TIMER -- sh -c 'echo up; exec sleep 20' || failed=1
                    touch went-on"""
        code = self.signalled(script, lambda p: os.killpg(p.pid, signal.SIGINT))
        self.assertEqual(code, -signal.SIGINT)
        self.assertFalse((self.repo / "went-on").exists(), "the script went on after Ctrl-C")
        self.assertEqual([e["exit"] for e in self.entries()], [130])

    def test_a_signal_to_the_timer_reaches_the_command(self):
        for sig in (signal.SIGTERM, signal.SIGHUP):
            script = "exec $TIMER -- sh -c 'echo $$ > pid; echo up; exec sleep 20'"
            self.assertEqual(self.signalled(script, lambda p: p.send_signal(sig)), -sig)
            with self.assertRaises(ProcessLookupError):
                os.kill(int((self.repo / "pid").read_text()), 0)

    def test_the_command_keeps_inherited_files(self):
        out = subprocess.run(["bash", "-c", "exec 3>&1; $TIMER -- sh -c 'echo three >&3'; $TIMER -- cat <(echo sub)"],
                             cwd=self.repo, env=ENV, capture_output=True, text=True)
        self.assertEqual((out.stdout, out.stderr), ("three\nsub\n", ""))

    def test_a_bad_time_does_not_fail_ci(self):
        script = """set -e; $TIMER --job a --seconds "" --exit 0; $TIMER --job b --seconds 4,2 --exit 0
                    $TIMER --job c --seconds 3 --exit x; $TIMER --job d --seconds nan; echo passed"""
        out = self.call(TIME, "--", "bash", "-c", script)
        self.assertEqual((out.returncode, out.stdout), (0, "passed\n"))
        self.assertEqual([(e["job"], e["seconds"]) for e in self.entries() if e["job"]], [("b", 4.2)])
        self.assertEqual(out.stderr.count("time not recorded"), 3)

    def test_starts_scripts_the_way_a_shell_does(self):
        script = self.repo / "ci.sh"
        script.write_text("echo ran $1\n")
        self.assertEqual(self.call(TIME, "--", "./ci.sh", "x").returncode, 126)
        script.chmod(0o755)
        self.assertEqual(self.call(TIME, "--", "./ci.sh", "x").stdout, "ran x\n")


class Audit(Base):
    def write(self, *runs):
        """runs: (days ago, seconds, exit code, {job: seconds})"""
        now = datetime.now(timezone.utc)
        lines = []
        for i, (days, seconds, code, jobs) in enumerate(runs):
            base = {"run": f"r{i}", "name": "ci", "start": (now - timedelta(days=days)).isoformat(), "commit": "c",
                    "exit": code}
            lines += [{**base, "job": job, "seconds": s} for job, s in {**jobs, None: seconds}.items()]
        self.log.write_text("".join(json.dumps(line) + "\n" for line in lines))

    def audit(self, *args):
        return self.call(AUDIT, "--local", *args)

    def test_reports_runs_and_jobs_of_the_last_30_days(self):
        good = {"lint": 5, "test": 50}
        self.write((40, 999, 0, {"test": 999}), (3, 60, 0, good), (2, 60, 0, good), (1, 3, 1, {"lint": 3}))
        out = self.audit().stdout
        self.assertIn("| ci | 3 | 1 | 60s / 60s | 0.03 |", out)  # the failed run counts as time, not as a fast run
        self.assertIn("| ci / test | 2 | 50s / 50s |", out)
        self.assertIn("| ci / lint | 3 | 5.0s / 5.0s |", out)
        self.assertNotIn("999", out)

    def test_since_and_until_split_before_and_after(self):
        self.write((5, 100, 0, {}), (1, 25, 0, {}))
        split = (datetime.now(timezone.utc) - timedelta(days=3)).strftime("%Y-%m-%dT%H:%M")
        self.assertIn("| ci | 1 | 0 | 100s / 100s |", self.audit("--until", split).stdout)
        self.assertIn("| ci | 1 | 0 | 25s / 25s |", self.audit("--since", split).stdout)

    def test_a_run_on_the_boundary_and_its_jobs_count_on_one_side_only(self):
        lines = [("a", "test", "10:00:05", 4), ("a", None, "09:59:58", 11), ("b", "test", "10:00:00", 0.4),
                 ("b", None, "10:00:00", 3), ("stopped", "test", "10:00:09", 9)]
        self.log.write_text("".join(json.dumps(
            {"run": run, "name": "ci", "job": job, "start": f"2026-12-20T{start}+00:00", "seconds": seconds, "exit": 0,
             "commit": "c"}) + "\n" for run, job, start, seconds in lines))
        before = self.audit("--since", "2026-12-20T09:00Z", "--until", "2026-12-20T10:00Z").stdout
        after = self.audit("--since", "2026-12-20T10:00Z").stdout
        self.assertIn("| ci | 1 | 0 | 11s / 11s |", before)
        self.assertIn("| ci / test | 1 | 4.0s / 4.0s |", before)
        self.assertIn("| ci | 1 | 0 | 3.0s / 3.0s |", after)
        self.assertIn("| ci / test | 1 | 0.4s / 0.4s |", after)

    def test_json_and_a_broken_line(self):
        self.write((1, 60, 0, {"test": 50}))
        with self.log.open("a") as log:
            log.write('{"run": "half a li')
        out = self.audit("--json")
        self.assertEqual(json.loads(out.stdout)["local"]["runs"][0]["run_p50_s"], 60)
        self.assertIn("1 unreadable line", out.stderr)

    def test_no_log_says_how_to_start_one(self):
        out = self.audit()
        self.assertEqual(out.returncode, 1)
        self.assertIn("ci-time.py", out.stderr)

    def test_a_repo_without_github_still_reports_its_local_runs(self):
        self.write((1, 60, 0, {}))
        (self.tmp / "bin").mkdir()
        gh = self.tmp / "bin" / "gh"
        gh.write_text("#!/bin/sh\nexit 1\n")
        gh.chmod(0o755)
        out = self.call(AUDIT, env=dict(ENV, PATH=f"{gh.parent}{os.pathsep}{ENV['PATH']}"))
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("| ci | 1 | 0 | 60s / 60s |", out.stdout)


if __name__ == "__main__":
    unittest.main()
