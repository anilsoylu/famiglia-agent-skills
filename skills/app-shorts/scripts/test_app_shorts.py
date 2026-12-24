#!/usr/bin/env python3
"""Tests for the app-shorts Python scripts. No network, no paid calls."""
import base64, importlib.util, json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


check, ranking, upload, media, video = map(load, ("check_post", "rank_posts", "postiz_upload", "generate_media", "make_video"))
FFMPEG = shutil.which("ffmpeg") and shutil.which("ffprobe")


def box(text, y=600, x=100, w=700, h=100, font=80):
    return {"text": text, "x": x, "y": y, "w": w, "h": h, "font": font}


class Text(unittest.TestCase):
    def run_text(self, slides, platform="tiktok"):
        errors, warnings = [], []
        check.check_text([{"texts": s} for s in slides], (1080, 1920), {"app": "Zed", "platform": platform, "kind": "slides"}, errors.append, warnings.append)
        return errors, warnings

    def test_good_story_passes(self):
        self.assertEqual(self.run_text([[box("why am I tired")], [box("then I tried Zed")]]), ([], []))

    def test_rules(self):
        for slides, want in (([[box("Zed is great")]], "slide 1"), ([[box("a")], [box("Zed")], [box("zed again")]], "2 times"),
                             ([[box("low", y=1700)]], "safe area"), ([[box("tiny", font=20)]], "at least 40"),
                             ([[box("Get it on the App Store")]], "store call"), ([[box("a"), box("b", y=650)]], "overlap")):
            self.assertTrue(any(want in e for e in self.run_text(slides)[0]), want)

    def test_tight_lines_do_not_overlap(self):
        self.assertEqual(self.run_text([[box("one"), box("two", y=690)], [box("Zed")]])[0], [])

    def test_name_inside_a_word_is_not_the_app(self):
        self.assertEqual(self.run_text([[box("organized")], [box("Zed")]])[0], [])


class Schedule(unittest.TestCase):
    def post(self, name, when, account="@a"):
        return name, {"platform": "tiktok", "account": account, "when": when}

    def test_spacing_and_daily_cap(self):
        d = "2027-01-05T{:02d}:00:00+03:00".format
        self.assertEqual(check.check_schedule([self.post("1", d(9)), self.post("2", d(12)), self.post("3", d(18))]), [])
        self.assertIn("less than 3 hours", check.check_schedule([self.post("1", d(9)), self.post("2", d(11))])[0])
        self.assertEqual(check.check_schedule([self.post("1", d(9)), self.post("2", d(9), "@b")]), [])
        self.assertIn("more than 3", check.check_schedule([self.post(str(h), d(h)) for h in (6, 10, 14, 18)])[0])
        self.assertIn("time zone", check.check_schedule([self.post("1", "2027-01-05T09:00:00")])[0])


@unittest.skipUnless(FFMPEG, "ffmpeg not found")
class Files(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.d)

    def make(self, name, size, *extra):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc=s={size}:r=30", *extra, str(self.d / name)], check=True)

    def check(self, **post):
        base = {"app": "Zed", "kind": "slides", "caption": "", "ai_generated": True, "account": "@a"}
        (self.d / "post.json").write_text(json.dumps({**base, **post}))
        return check.check_post(self.d / "post.json")[1]

    def test_tall_slides_fit_tiktok_not_instagram(self):
        for n in ("1.jpg", "2.jpg"):
            self.make(n, "1080x1920", "-frames:v", "1")
        self.assertEqual(self.check(platform="tiktok", files=["1.jpg", "2.jpg"]), [])
        self.assertIn("1080x1350", self.check(platform="instagram", files=["1.jpg", "2.jpg"])[0])
        self.assertIn("in a row", self.check(platform="tiktok", files=["1.jpg", "2.jpg"], app_screens=[2, 3])[0])

    def test_png_and_missing_files_fail(self):
        self.make("1.png", "1080x1920", "-frames:v", "1")
        errors = self.check(platform="tiktok", files=["1.png", "none.jpg"])
        self.assertTrue(any("must be JPEG" in e for e in errors) and any("missing" in e for e in errors))

    def test_make_video(self):
        self.make("wide.mp4", "640x360", "-t", "2")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=300:d=4", str(self.d / "v.wav")], check=True)
        (self.d / "s.srt").write_text("1\n00:00:00,000 --> 00:00:02,000\nNeden ğüşiöç?\n")
        r = subprocess.run([sys.executable, str(HERE / "make_video.py"), "--clip", f"{self.d}/wide.mp4", "--clip", f"{self.d}/wide.mp4@0.5-1.5",
                            "--audio", f"{self.d}/v.wav", "--srt", f"{self.d}/s.srt", "--out", f"{self.d}/o.mp4"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("WARN", r.stdout)
        p = check.probe(self.d / "o.mp4")
        self.assertEqual((p["w"], p["h"], p["codec"], p["audio"]), (1080, 1920, "h264", True))
        self.assertAlmostEqual(p["seconds"], 3, delta=.15)


class Rank(unittest.TestCase):
    def rows(self, *r):
        return [dict(zip(("post", "format", "views", "downloads", "saves"), x)) for x in r]

    def test_fewer_views_can_win(self):
        g = ranking.rank(self.rows(*[(i, "viral", 580194, 30, None) for i in range(3)], *[(i, "story", 78984, 36, None) for i in range(3)]))
        self.assertEqual([x["format"] for x in g], ["story", "viral"])
        self.assertEqual(g[0]["verdict"], "enough to compare")

    def test_unknown_is_not_zero_and_one_post_is_too_early(self):
        g = ranking.rank(self.rows(("a", "x", 1000, None, None), ("b", "x", 1000, 5, None), ("c", "y", 1000, None, None)))
        self.assertEqual((g[0]["per_1k"], g[1]["per_1k"]), (5, None))
        self.assertIn("too early", g[0]["verdict"])


class Upload(unittest.TestCase):
    def test_key_only_goes_over_https(self):
        self.assertEqual(upload.endpoint("https://p.example/api/"), "https://p.example/api/public/v1/upload")
        self.assertRaises(ValueError, upload.endpoint, "http://p.example/api")

    def test_redirects_are_not_followed(self):
        self.assertIsNone(upload.NoRedirect().redirect_request(None, None, 302, "", {}, "https://other.example"))


class Media(unittest.TestCase):
    def test_requests_and_replies(self):
        with tempfile.TemporaryDirectory() as d:
            ref = Path(d, "r.png")
            ref.write_bytes(b"x")
            for p in media.PROVIDERS:
                url, _, body = media.image_request(p, "m", "hi", [str(ref)], "9:16")
                self.assertTrue(url.startswith("https://"))
                self.assertIn(base64.b64encode(b"x").decode(), json.dumps(body))
        b64 = base64.b64encode(b"img").decode()
        self.assertEqual(media.image_bytes("openai", {"data": [{"b64_json": b64}]}), b"img")
        self.assertEqual(media.image_bytes("gemini", {"steps": [{"type": "model_output", "content": [{"type": "image", "data": b64}]}]}), b"img")
        self.assertIsNone(media.image_bytes("gemini", {"steps": []}))

    def test_clip_body_follows_the_schema(self):
        self.assertEqual(media.clip_body({"start_image_url": {}, "duration": {"enum": ["3", "5"]}}, "u", "p", 5), {"start_image_url": "u", "prompt": "p", "duration": "5"})
        self.assertEqual(media.clip_body({"image_url": {}, "duration": {"enum": ["4s"]}}, "u", "p", 4)["duration"], "4s")
        self.assertRaises(ValueError, media.clip_body, {"image_url": {}, "duration": {"enum": ["4s"]}}, "u", "p", 5)

    def test_dry_run_is_the_default_and_hides_the_key(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "p.txt").write_text("a cup")
            r = subprocess.run([sys.executable, str(HERE / "generate_media.py"), "image", "--provider", "openai", "--prompt-file", f"{d}/p.txt", "--out", f"{d}/o.png"],
                               capture_output=True, text=True, env={**os.environ, "OPENAI_API_KEY": "sk-secret"})
            self.assertTrue(json.loads(r.stdout)["dry_run"])
            self.assertNotIn("sk-secret", r.stdout + r.stderr)
            self.assertFalse(Path(d, "o.png").exists())


if __name__ == "__main__":
    unittest.main()
