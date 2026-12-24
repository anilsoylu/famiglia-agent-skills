#!/usr/bin/env python3
"""Generate one image, or one clip from an image, with the provider the user chose. Without --live it only shows the request.

  python3 generate_media.py image --provider gemini|openai|openrouter|fal --prompt-file p.txt --out cover.png [--ref ref.png] [--live]
  python3 generate_media.py clip  --provider fal --model <endpoint id> --image cover.png --prompt-file p.txt --seconds 5 --out clip.mp4 [--live]

Every --live call costs money. Keys come from GEMINI_API_KEY, OPENAI_API_KEY, OPENROUTER_API_KEY or FAL_KEY and are never
printed. Each result is logged in media-log.jsonl next to the output, so the AI label is never forgotten. Default models
were checked in Dec 2026; override with --model.
"""
import argparse, base64, json, mimetypes, os, sys, time, urllib.error, urllib.request
from pathlib import Path
from urllib.parse import quote, urlparse

PROVIDERS = {
    "gemini": ("GEMINI_API_KEY", "gemini-nano-banana-3", "https://ai.google.dev/gemini-api/docs/pricing"),
    "openai": ("OPENAI_API_KEY", "gpt-image-2.6-flare", "https://platform.openai.com/docs/pricing"),
    "openrouter": ("OPENROUTER_API_KEY", "google/gemini-nano-banana-3", "https://openrouter.ai/models?output_modalities=image"),
    "fal": ("FAL_KEY", "fal-ai/nano-banana-pro", "https://fal.ai/pricing"),
}
OPENAI_SIZE = {"9:16": "1152x2048", "4:5": "1024x1280", "1:1": "1024x1024"}
QUEUE = "https://queue.fal.run/"


def data_url(path):
    kind = mimetypes.guess_type(path)[0]
    if kind not in ("image/png", "image/jpeg", "image/webp"):
        sys.exit(f"{path}: use a PNG, JPEG or WebP image")
    return f"data:{kind};base64,{base64.b64encode(Path(path).read_bytes()).decode()}"


def image_request(provider, model, prompt, refs, ratio):
    """(url, headers without the key, body) for one image."""
    urls = [data_url(r) for r in refs]
    if provider == "gemini":
        parts = [{"type": "text", "text": prompt}]
        parts += [{"type": "image", "mime_type": u[5:u.index(";")], "data": u.split(",", 1)[1]} for u in urls]
        return ("https://generativelanguage.googleapis.com/v1beta/interactions", {"Api-Revision": "2026-05-20"},
                {"model": model, "input": parts, "response_format": {"type": "image", "aspect_ratio": ratio, "image_size": "1K"}})
    if provider == "openai":
        body = {"model": model, "prompt": prompt, "size": OPENAI_SIZE[ratio]}
        if urls:
            body["images"] = [{"image_url": u} for u in urls]
        return f"https://api.openai.com/v1/images/{'edits' if urls else 'generations'}", {}, body
    if provider == "openrouter":
        body = {"model": model, "prompt": prompt, "aspect_ratio": ratio}
        if urls:
            body["input_references"] = [{"type": "image_url", "image_url": {"url": u}} for u in urls]
        return "https://openrouter.ai/api/v1/images", {}, body
    body = {"prompt": prompt, "aspect_ratio": ratio}
    if urls:
        body["image_urls"] = urls
        model = model if model.endswith("/edit") else model + "/edit"
    return QUEUE + model, {}, body


def image_bytes(provider, reply):
    if provider == "gemini":
        found = [c["data"] for s in reply.get("steps", []) if s.get("type") == "model_output" for c in s.get("content", []) if c.get("type") == "image" and c.get("data")]
        return base64.b64decode(found[-1]) if found else None
    if provider == "fal":
        images = reply.get("images") or []
        return download(images[0]["url"]) if images else None
    items = reply.get("data") or []
    return base64.b64decode(items[0]["b64_json"]) if items and items[0].get("b64_json") else None


def clip_body(props, image, prompt, seconds):
    """fal's video models name the start image and write the duration differently; follow the model's own schema."""
    field = next((f for f in ("start_image_url", "image_url") if f in props), None)
    if not field:
        raise ValueError("this fal model takes no start image; pick an image-to-video endpoint")
    body = {field: image, "prompt": prompt}
    if "duration" in props:
        spec = props["duration"]
        allowed = spec.get("enum") or next((o["enum"] for o in spec.get("anyOf", []) if "enum" in o), None)
        if allowed:
            pick = next((v for v in allowed if str(v).rstrip("s") == str(seconds)), None)
            if pick is None:
                raise ValueError(f"--seconds {seconds} is not offered; this model takes {', '.join(map(str, allowed))}")
            body["duration"] = pick
        else:
            body["duration"] = str(seconds) if spec.get("type") == "string" else seconds
    if "aspect_ratio" in props:
        body["aspect_ratio"] = "9:16"
    return body


def call(url, headers, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json", "User-Agent": "app-shorts", **headers})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code} from {urlparse(url).hostname}: {e.read(600).decode(errors='replace')}")
    except urllib.error.URLError as e:
        sys.exit(f"{urlparse(url).hostname}: {e.reason}")


def download(url):
    if urlparse(url).scheme != "https":
        sys.exit("the provider returned a link that isn't https")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "app-shorts"}), timeout=300) as r:
        return r.read()


def fal_run(url, auth, body, limit=900):
    job = call(url, auth, body)
    status, result = job["status_url"], job["response_url"]
    if not (status.startswith(QUEUE) and result.startswith(QUEUE)):
        sys.exit("fal returned an unexpected address; the key was not sent there")
    end = time.time() + limit
    while time.time() < end:
        s = call(status, auth)
        if s["status"] == "COMPLETED":
            if s.get("error"):
                sys.exit(f"fal: {s['error']}")
            return call(result, auth)
        time.sleep(3)
    sys.exit(f"still running after {limit} s and may still be billed. Check it at {status}")


def fal_schema(model):
    d = call(f"https://fal.ai/api/openapi/queue/openapi.json?endpoint_id={quote(model, safe='')}", {})
    for name, s in ((d or {}).get("components") or {}).get("schemas", {}).items():
        if name.endswith("Input") and "prompt" in s.get("properties", {}) and "Element" not in name:
            return s["properties"]
    sys.exit(f"fal has no model called {model}")


def shorten(v):
    if isinstance(v, dict):
        return {k: shorten(x) for k, x in v.items()}
    if isinstance(v, list):
        return [shorten(x) for x in v]
    return v[:60] + f"… ({len(v)} characters)" if isinstance(v, str) and len(v) > 400 else v


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["image", "clip"])
    ap.add_argument("--provider", required=True, choices=PROVIDERS)
    ap.add_argument("--model")
    ap.add_argument("--prompt-file", required=True)
    ap.add_argument("--ref", action="append", default=[], help="reference image; repeat for more")
    ap.add_argument("--image", help="clip: the start image")
    ap.add_argument("--seconds", type=int, default=5)
    ap.add_argument("--ratio", choices=OPENAI_SIZE, default="9:16")
    ap.add_argument("--out", required=True)
    ap.add_argument("--live", action="store_true", help="send the request and pay for it")
    a = ap.parse_args()
    env, default, prices = PROVIDERS[a.provider]
    prompt, model = Path(a.prompt_file).read_text().strip(), a.model or default
    if a.kind == "clip":
        if a.provider != "fal" or not a.model or not a.image:
            sys.exit("clips need --provider fal, --image and an explicit --model, because the price per second differs a lot")
        try:
            url, extra, body = QUEUE + model, {}, clip_body(fal_schema(model), data_url(a.image), prompt, a.seconds)
        except ValueError as e:
            sys.exit(str(e))
    else:
        url, extra, body = image_request(a.provider, model, prompt, a.ref, a.ratio)
    if not a.live:
        print(json.dumps({"dry_run": True, "url": url, "body": shorten(body), "key_set": bool(os.environ.get(env)), "prices": prices}, indent=2, ensure_ascii=False))
        return
    key = os.environ.get(env)
    if not key:
        sys.exit(f"{env} is not set")
    auth = {"x-goog-api-key": key} if a.provider == "gemini" else {"Authorization": f"{'Key' if a.provider == 'fal' else 'Bearer'} {key}"}
    reply = fal_run(url, auth, body) if a.provider == "fal" else call(url, {**auth, **extra}, body)
    raw = download(reply["video"]["url"]) if a.kind == "clip" else image_bytes(a.provider, reply)
    if not raw:
        sys.exit(f"no {a.kind} in the reply (often a refused prompt): {json.dumps(shorten(reply))[:600]}")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(raw)
    with open(out.parent / "media-log.jsonl", "a") as f:
        f.write(json.dumps({"file": out.name, "ai_generated": True, "provider": a.provider, "model": model, "prompt": prompt}, ensure_ascii=False) + "\n")
    print(f"{out} ({len(raw) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
