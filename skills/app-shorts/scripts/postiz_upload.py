#!/usr/bin/env python3
"""Upload local files to Postiz and print [{file, id, path}] as JSON. It uploads media only and never creates a post.

  POSTIZ_API_URL=https://<your-postiz>/api POSTIZ_API_KEY=... python3 postiz_upload.py 01.jpg 02.jpg

The Postiz MCP takes media by URL only, so local files go up here first and the printed `path` goes into the MCP call.
The key is read from the environment and never printed. Without POSTIZ_API_URL it uses Postiz Cloud.
"""
import json, mimetypes, os, sys, urllib.error, urllib.request, uuid
from pathlib import Path
from urllib.parse import urlparse

TYPES = {"image/jpeg", "image/png", "image/webp", "video/mp4"}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):  # a redirect would carry the key to another address
        return None


OPEN = urllib.request.build_opener(NoRedirect).open


def endpoint(base):
    u = urlparse(base)
    if u.scheme != "https" and u.hostname not in ("localhost", "127.0.0.1"):
        raise ValueError("POSTIZ_API_URL must start with https://")
    return base.rstrip("/") + "/public/v1/upload"


def multipart(name, data, kind):
    edge = uuid.uuid4().hex
    safe = name.replace('"', "_").replace("\r", "_").replace("\n", "_")
    head = f'--{edge}\r\nContent-Disposition: form-data; name="file"; filename="{safe}"\r\nContent-Type: {kind}\r\n\r\n'
    return head.encode() + data + f"\r\n--{edge}--\r\n".encode(), f"multipart/form-data; boundary={edge}"


def upload(url, key, path):
    kind = mimetypes.guess_type(path.name)[0]
    if kind not in TYPES:
        raise ValueError(f"{path.name}: {kind or 'unknown type'}; use JPEG, PNG, WebP or MP4")
    body, ctype = multipart(path.name, path.read_bytes(), kind)
    req = urllib.request.Request(url, data=body, headers={"Authorization": key, "Content-Type": ctype, "User-Agent": "app-shorts"})
    with OPEN(req, timeout=300) as r:
        d = json.load(r)
    return {"file": str(path), "id": d["id"], "path": d["path"]}


def main(argv):
    if not argv:
        sys.exit(__doc__)
    key = os.environ.get("POSTIZ_API_KEY")
    if not key:
        sys.exit("POSTIZ_API_KEY is not set. Copy it from Postiz > Settings > Developers > Public API into your shell.")
    files = [Path(a) for a in argv]
    absent = [str(f) for f in files if not f.is_file()]
    if absent:
        sys.exit(f"no such file: {', '.join(absent)}")
    done = []
    try:
        url = endpoint(os.environ.get("POSTIZ_API_URL", "https://api.postiz.com"))
        for f in files:
            done.append(upload(url, key, f))
    except urllib.error.HTTPError as e:
        hint = {401: "the key is wrong", 413: "the file is too large for the server or its proxy"}.get(e.code, "check POSTIZ_API_URL; self-hosted ends in /api")
        print(json.dumps(done, indent=2))
        sys.exit(f"upload of {files[len(done)].name} failed: HTTP {e.code}, {hint}")
    except (ValueError, KeyError, OSError) as e:
        print(json.dumps(done, indent=2))
        sys.exit(f"upload failed: {e}")
    print(json.dumps(done, indent=2))


if __name__ == "__main__":
    main(sys.argv[1:])
