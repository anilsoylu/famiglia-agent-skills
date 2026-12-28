#!/usr/bin/env python3
"""Tests for docker-measure.py with a fake `docker`, so no daemon is needed."""
import io, json, os, stat, subprocess, sys, tarfile, tempfile, unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("docker-measure.py")
FAKE = '''#!{python}
import json, os, sys
a, d = sys.argv[1:], os.environ["FAKE_DIR"]
state = json.load(open(d + "/state.json"))
with open(d + "/calls.log", "a") as f: f.write(json.dumps(a) + "\\n")
if a[0] == "buildx":
    src = open(a[-1] + "/app.js").read()
    with open(d + "/seen.log", "a") as f: f.write(json.dumps(src) + "\\n")
    if state.get("fail_on_change") and src != "original": sys.exit("build broke")
elif a[:2] == ["image", "inspect"]: print(json.dumps([{{"Config": state["config"]}}]))
elif a[0] == "history": print(state["history"])
elif a[0] == "save": sys.stdout.buffer.write(open(d + "/image.tar", "rb").read())
elif a[0] == "run": print("cid")
elif a[0] == "inspect": print(json.dumps([{{"State": state["container"]}}]))
elif a[0] == "top": print("UID PID CMD\\n1000 1 node")
elif a[0] == "stats": print("12MiB / 1GiB")
'''


def tar_bytes(files, mode="w"):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode=mode) as t:
        for name, data in files:
            info = tarfile.TarInfo(name)
            info.size = len(data)
            t.addfile(info, io.BytesIO(data))
    return buf.getvalue()


class DockerMeasure(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.ctx = self.dir / "ctx"
        self.ctx.mkdir()
        (self.ctx / "app.js").write_text("original")
        (self.ctx / "Dockerfile").write_text("FROM scratch\n")
        fake = self.dir / "docker"
        fake.write_text(FAKE.format(python=sys.executable))
        fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
        self.state = {"config": {"User": "node", "Env": ["PATH=/bin"], "Cmd": ["node", "app.js"]}, "history": "CMD",
                      "container": {"Status": "running", "Health": {"Status": "healthy"}, "ExitCode": 0}}
        self.layers = [[("app/app.js", b"x" * 100)]]

    def measure(self, *args, ok=True):
        (self.dir / "state.json").write_text(json.dumps(self.state))
        blobs = [(f"blobs/sha256/{i}", tar_bytes(files, "w:gz")) for i, files in enumerate(self.layers)]
        manifest = json.dumps([{"Layers": [n for n, _ in blobs]}]).encode()
        config = ("blobs/sha256/config", b'{"architecture":"amd64"}')
        (self.dir / "image.tar").write_bytes(tar_bytes([config, *blobs, ("manifest.json", manifest)]))
        out = self.dir / "out.json"
        env = {**os.environ, "PATH": f"{self.dir}:{os.environ['PATH']}", "FAKE_DIR": str(self.dir)}
        p = subprocess.run([sys.executable, str(SCRIPT), "--context", str(self.ctx), "--json", str(out), *args],
                           capture_output=True, text=True, env=env)
        self.assertEqual(p.returncode == 0, ok, p.stderr)
        self.output = p.stdout + p.stderr
        return json.loads(out.read_text()) if ok else None

    def test_finds_a_secret_file_that_a_later_layer_deleted(self):
        self.layers = [[("app/.env", b"K=v"), ("app/.env.example", b""), ("etc/ssl/ca.pem", b"")], [("app/.wh..env", b"")]]
        self.assertEqual(self.measure()["image"]["sensitive_files"], ["app/.env"])

    def test_names_secret_build_args_without_their_value(self):
        self.state["history"] = "RUN |1 NPM_TOKEN=hunter2 /bin/sh -c npm ci"
        self.assertEqual(self.measure()["image"]["secret_names"], ["NPM_TOKEN"])
        self.assertNotIn("hunter2", self.output)

    def test_sees_a_shell_form_cmd_behind_an_entrypoint(self):
        self.state["config"].update(Entrypoint=["docker-entrypoint.sh"], Cmd=["/bin/sh", "-c", "npm start"])
        self.assertTrue(self.measure()["image"]["shell_form"])

    def test_touch_builds_the_change_and_restores_the_file(self):
        self.measure("--touch", "app.js", "--skip-no-cache")
        seen = [json.loads(l) for l in (self.dir / "seen.log").read_text().splitlines()]
        self.assertIn("original\n", seen)
        self.assertEqual(seen[-1], "original")
        self.assertEqual((self.ctx / "app.js").read_text(), "original")

    def test_touch_restores_the_file_when_the_build_fails(self):
        self.state["fail_on_change"] = True
        self.measure("--touch", "app.js", "--skip-no-cache", ok=False)
        self.assertEqual((self.ctx / "app.js").read_text(), "original")

    def test_reports_a_killed_container_and_removes_it(self):
        self.state["container"]["ExitCode"] = 137
        self.assertTrue(self.measure("--run")["container"]["killed"])
        self.assertIn(["rm", "-f", "cid"], [json.loads(l) for l in (self.dir / "calls.log").read_text().splitlines()])


if __name__ == "__main__":
    unittest.main()
