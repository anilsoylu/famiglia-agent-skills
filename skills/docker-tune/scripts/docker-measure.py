#!/usr/bin/env python3
"""Measure a Docker image build: rebuild times, size, leaked files, user, and how the container stops.

  docker-measure.py --context . --touch src/index.ts --json before.json
  docker-measure.py --context . --touch src/index.ts --run --run-arg=-e --run-arg=PORT=3000 --json after.json
  docker-measure.py --compare before.json after.json

It uses the current Docker context, so a remote one works too. It builds one tag (docker-tune-measure:<hash>), removes
only the container it started, and never prunes. Secret values are never printed, only their names.
"""
import argparse, hashlib, json, re, signal, subprocess, sys, tarfile, time
from pathlib import Path

SECRET_NAME = re.compile(r"(?:^|_)(?:SECRET|TOKEN|PASSWORD|PASSWD|PWD|PSW|APIKEY|API_KEY|PRIVATE_KEY|ACCESS_KEY|CREDENTIALS?)(?:_|$)", re.I)
SENSITIVE = re.compile(
    r"(?:^|/)(?:\.env(?:\.(?!example$|sample$|template$)[\w.-]+)?|\.npmrc|\.netrc|\.pypirc|id_(?:rsa|ed25519|ecdsa)"
    r"|\.git/config|\.aws/credentials|\.docker/config\.json|credentials\.json|service-?account[\w-]*\.json)$")
KEY_FILE = re.compile(r"\.(?:pem|key|p12|pfx)$")
SYSTEM_DIRS = ("etc/ssl/", "etc/pki/", "usr/", "opt/java/", "proc/", "sys/")


def docker(*args, check=True):
    p = subprocess.run(["docker", *args], capture_output=True, text=True)
    if check and p.returncode:
        sys.exit(f"docker {args[0]} failed:\n{(p.stderr or p.stdout).strip()[-3000:]}")
    return p


def build(opts, tag, *extra):
    args = ["buildx", "build", "--load", "-t", tag, "-f", str(opts.file)]
    for flag, values in (("--build-arg", opts.build_arg), ("--secret", opts.secret)):
        for v in values:
            args += [flag, v]
    if opts.target:
        args += ["--target", opts.target]
    if opts.platform:
        args += ["--platform", opts.platform]
    start = time.monotonic()
    docker(*args, *extra, str(opts.context))
    return round(time.monotonic() - start, 1)


def build_with_touch(opts, tag):
    """Time a rebuild after a one-byte change to a source file. mtime alone doesn't invalidate the cache."""
    path = opts.context / opts.touch
    original = path.read_bytes()
    changed = original + b"\n"
    path.write_bytes(changed)
    try:
        return build(opts, tag)
    finally:
        if path.read_bytes() == changed:  # leave the file alone if someone edited it meanwhile
            path.write_bytes(original)


def is_sensitive(name):
    name = name.removeprefix("./")
    if "node_modules/" in name or "site-packages/" in name:
        return False
    return bool(SENSITIVE.search(name) or (KEY_FILE.search(name) and not name.startswith(SYSTEM_DIRS)))


def read_layers(tag):
    """Read every layer, so a file that a later layer deleted is still found."""
    blobs, manifest = {}, None
    proc = subprocess.Popen(["docker", "save", tag], stdout=subprocess.PIPE)
    with tarfile.open(fileobj=proc.stdout, mode="r|") as outer:
        for member in outer:
            if not member.isfile():
                continue
            f = outer.extractfile(member)
            if member.name == "manifest.json":
                manifest = json.load(f)
                continue
            try:
                with tarfile.open(fileobj=f, mode="r|*") as layer:
                    files = [(m.name, m.size) for m in layer if m.isfile()]
            except (tarfile.TarError, EOFError, OSError):
                continue  # config or attestation JSON, not a layer
            blobs[member.name] = {"stored": member.size, "unpacked": sum(s for _, s in files),
                                  "sensitive": sorted(n for n, _ in files if is_sensitive(n))}
    proc.stdout.close()
    if proc.wait() or not manifest:
        sys.exit("docker save failed, so the layers could not be read")
    return [blobs[n] for n in manifest[0]["Layers"] if n in blobs], len(manifest[0]["Layers"])


def inspect_image(tag):
    config = json.loads(docker("image", "inspect", tag).stdout)[0]["Config"]
    history = docker("history", "--no-trunc", "--format", "{{.CreatedBy}}", tag).stdout
    env_names = {e.split("=", 1)[0] for e in config.get("Env") or []}
    arg_names = set(re.findall(r"\b([A-Za-z_][A-Za-z0-9_]*)=", history))
    layers, layer_count = read_layers(tag)
    commands = [config.get("Entrypoint") or [], config.get("Cmd") or []]  # a base image's entrypoint can hide the CMD
    return {
        "stored_mb": round(sum(b["stored"] for b in layers) / 1e6, 1),
        "unpacked_mb": round(sum(b["unpacked"] for b in layers) / 1e6, 1),
        "layers": layer_count,
        "layers_read": len(layers),
        "user": config.get("User") or "root",
        "healthcheck": bool(config.get("Healthcheck")),
        "shell_form": any(c[:2] == ["/bin/sh", "-c"] for c in commands),
        "secret_names": sorted(n for n in env_names | arg_names if SECRET_NAME.search(n)),
        "sensitive_files": sorted({n for b in layers for n in b["sensitive"]}),
    }


def run_container(opts, tag):
    cid = docker("run", "-d", *opts.run_arg, tag).stdout.strip()
    try:
        start, status = time.monotonic(), "running"
        while time.monotonic() - start < opts.ready_seconds:
            state = json.loads(docker("inspect", cid).stdout)[0]["State"]
            status = (state.get("Health") or {}).get("Status") or state["Status"]
            if status in ("healthy", "exited", "dead"):
                break
            time.sleep(0.5)
        ready = round(time.monotonic() - start, 1)
        if status in ("exited", "dead"):
            logs = docker("logs", "--tail", "20", cid, check=False)
            return {"state": status, "exit_code": state["ExitCode"], "logs": (logs.stdout + logs.stderr)[-2000:]}
        top = docker("top", cid, "-eo", "uid,pid,args", check=False).stdout.splitlines()[1:]
        memory = docker("stats", "--no-stream", "--format", "{{.MemUsage}}", cid, check=False).stdout.split("/")[0].strip()
        start = time.monotonic()
        docker("stop", "-t", str(opts.stop_timeout), cid)
        stop = round(time.monotonic() - start, 1)
        code = json.loads(docker("inspect", cid).stdout)[0]["State"]["ExitCode"]
        return {"state": status, "healthy_after_s": ready if status == "healthy" else None,
                "process_uids": sorted({line.split()[0] for line in top if line.split()}),
                "memory": memory, "stop_s": stop, "exit_code": code, "killed": code == 137}
    finally:
        docker("rm", "-f", cid, check=False)


def rows(r):
    i, c = r["image"], r.get("container") or {}
    yield "rebuild, nothing changed (s)", r["build"]["unchanged_s"]
    yield "rebuild, one source file changed (s)", r["build"].get("source_change_s")
    yield "build, no layer cache (s)", r["build"].get("no_cache_s")
    yield "layers as stored (MB)", i["stored_mb"]
    yield "layers unpacked (MB)", i["unpacked_mb"]
    yield "layers", i["layers"]
    yield "image user", i["user"]
    yield "healthcheck in image", i["healthcheck"]
    yield "shell-form command", i["shell_form"]
    yield "secret-like names in ENV or history", ", ".join(i["secret_names"]) or "none"
    yield "sensitive files in any layer", ", ".join(i["sensitive_files"]) or "none"
    if c:
        yield "container state", c["state"]
        yield "healthy after (s)", c.get("healthy_after_s")
        yield "process uids", ", ".join(c.get("process_uids", []))
        yield "memory when idle", c.get("memory")
        yield "stop time (s)", c.get("stop_s")
        yield "exit code after stop", f"{c['exit_code']}{' (killed: SIGTERM ignored)' if c.get('killed') else ''}"


def show(v):
    return "not measured" if v is None else {True: "yes", False: "no"}[v] if isinstance(v, bool) else v


def print_table(*results):
    tables = [dict(rows(r)) for r in results]
    keys = list(dict.fromkeys(k for t in tables for k in t))
    head = ["value"] if len(tables) == 1 else ["before", "after"]
    print("| | " + " | ".join(head) + " |\n|---|" + "---|" * len(head))
    for k in keys:
        print(f"| {k} | " + " | ".join(str(show(t.get(k))) for t in tables) + " |")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--context", type=Path, default=Path("."))
    p.add_argument("-f", "--file", type=Path, help="Dockerfile (default: <context>/Dockerfile)")
    p.add_argument("--target")
    p.add_argument("--platform", help="the platform the server runs, such as linux/amd64")
    p.add_argument("--build-arg", action="append", default=[])
    p.add_argument("--secret", action="append", default=[])
    p.add_argument("--touch", type=Path, help="source file, relative to the context, for the source-change rebuild")
    p.add_argument("--skip-no-cache", action="store_true", help="skip the slowest build")
    p.add_argument("--run", action="store_true", help="also start the container, then stop it")
    p.add_argument("--run-arg", action="append", default=[], help="extra docker run argument, repeatable")
    p.add_argument("--ready-seconds", type=float, default=30, help="longest wait for the container to be healthy")
    p.add_argument("--stop-timeout", type=int, default=10)
    p.add_argument("--json", type=Path, help="save the result here")
    p.add_argument("--compare", nargs=2, type=Path, metavar=("BEFORE", "AFTER"))
    opts = p.parse_args()

    if opts.compare:
        print_table(*(json.loads(f.read_text()) for f in opts.compare))
        return 0
    opts.file = opts.file or opts.context / "Dockerfile"
    if opts.touch and not (opts.context / opts.touch).is_file():
        p.error(f"--touch {opts.touch}: no such file in {opts.context}")
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # so the finally blocks run

    tag = "docker-tune-measure:" + hashlib.sha256(str(opts.file.resolve()).encode()).hexdigest()[:12]
    build(opts, tag)  # pulls the base images and fills the cache, so the timed builds are comparable
    times = {}
    if not opts.skip_no_cache:
        times["no_cache_s"] = build(opts, tag, "--no-cache")
    times["unchanged_s"] = build(opts, tag)
    if opts.touch:
        times["source_change_s"] = build_with_touch(opts, tag)
        build(opts, tag)  # the image to inspect is the one without the change
    result = {"build": times, "image": inspect_image(tag)}
    if opts.run:
        result["container"] = run_container(opts, tag)
    if opts.json:
        opts.json.write_text(json.dumps(result, indent=2) + "\n")
    print_table(result)
    if result["image"]["layers_read"] < result["image"]["layers"]:
        print(f"\nOnly {result['image']['layers_read']} of {result['image']['layers']} layers could be read "
              "(zstd needs Python 3.14), so sizes and the file check are incomplete.")
    if (result.get("container") or {}).get("logs"):
        print("\nThe container exited by itself. Last log lines:\n" + result["container"]["logs"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
