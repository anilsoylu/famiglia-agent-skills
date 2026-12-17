#!/usr/bin/env python3
"""Fixture tests for skill-stats.py --weekly. Stdlib only, temp transcripts only.

Usage: python3 scripts/test_skill_stats.py
"""
import contextlib, importlib.util, io, json, tempfile, unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("skill_stats", Path(__file__).with_name("skill-stats.py"))
stats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stats)


def line(mid, req, ts, out, write, read, model="claude-opus-5-5"):
    usage = {"input_tokens": 2, "cache_creation_input_tokens": write, "cache_read_input_tokens": read, "output_tokens": out}
    return json.dumps({"type": "assistant", "requestId": req, "timestamp": ts, "sessionId": "s",
                       "message": {"id": mid, "model": model, "usage": usage}}, separators=(",", ":")) + "\n"


class WeeklyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        proj = root / "-Users-x-famiglia"
        (proj / "s1" / "subagents").mkdir(parents=True)
        (root / "-Users-x-other").mkdir()
        # 2026-12-14 is a Monday; 2026-12-07 the Monday before.
        (proj / "s1.jsonl").write_text(
            line("m1", "r1", "2026-12-14T10:00:00Z", 100, 1000, 5000) * 2  # one call, two content-block lines
            + line("m2", "r2", "2026-12-15T10:00:00Z", 50, 0, 3000, "<synthetic>")
            + line("m3", "r3", "2026-12-08T10:00:00Z", 40, 200, 800))
        (proj / "s2.jsonl").write_text(line("m3", "r3", "2026-12-08T10:00:00Z", 40, 200, 800))  # resumed copy
        (proj / "s1" / "subagents" / "agent-a.jsonl").write_text(
            line("m4", "r4", "2026-12-16T10:00:00Z", 100, 500, 2000, "claude-haiku-5-5"))
        (proj / "s1" / "subagents" / "agent-a.meta.json").write_text('{"agentType": "worker"}')
        (root / "-Users-x-other" / "o.jsonl").write_text(line("m9", "r9", "2026-12-14T10:00:00Z", 999, 9, 9))
        self.root = root

    def tearDown(self):
        self.tmp.cleanup()

    def test_totals_per_week(self):
        weeks = stats.weekly(self.root, "", "famiglia")
        self.assertEqual(list(weeks), ["2026-12-07", "2026-12-14"])
        a, b = weeks["2026-12-07"], weeks["2026-12-14"]
        self.assertEqual((a["calls"], a["out"], a["write"], a["reread"]), (1, 40, 200, 800))
        self.assertEqual((b["calls"], b["out"], b["write"], b["reread"]), (2, 200, 1500, 7000))
        self.assertEqual(dict(b["models"]), {"opus-5-5": 100, "haiku-5-5": 100})
        self.assertEqual(dict(b["agents"]), {"main": 100, "worker": 100})
        self.assertEqual(stats.share(b["models"]), "opus-5-5 50%, haiku-5-5 50%")

    def test_week_start_and_all_projects(self):
        weeks = stats.weekly(self.root, "", "", week_start=6)  # Sunday weeks
        self.assertEqual(list(weeks), ["2026-12-06", "2026-12-13"])
        self.assertEqual(weeks["2026-12-13"]["out"], 100 + 100 + 999)

    def test_print_smoke(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            stats.report_weekly(stats.weekly(self.root, "", "famiglia"), {"2026-12-14": [1, 2]})
        self.assertIn("| 2026-12-14 | 2 | 200 |", buf.getvalue())
        self.assertIn("main 50%, worker 50%", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
