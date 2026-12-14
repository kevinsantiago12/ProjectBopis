"""Generate pictures with OpenAI's Images API (the ChatGPT image model) for ProjectBopis.

    py -3 Tools/ImageGen/gen_image.py --name sari_sari_sign "a hand-painted sari-sari store sign, Manila 2002, ..."
    py -3 Tools/ImageGen/gen_image.py --name poster --n 2 --size 1024x1536 --quality high "..."
    py -3 Tools/ImageGen/gen_image.py --name curtain --ref ArtSource/ref.png "the same print, tileable"
    py -3 Tools/ImageGen/gen_image.py --check          (is the key there? sends nothing)

Results land in ArtSource/Generated/<date>/<name>_<i>.png for review, each with a .json beside it (prompt, model, size,
quality, token usage). Nothing is edited or imported here: pictures go into the game only after they have been looked at.

The key is the user's own, read from the OPENAI_API_KEY environment variable, or from the Windows user environment
(HKCU\\Environment) when this shell started before it was set. It is never printed, logged or written to a file.
Set it once with:   setx OPENAI_API_KEY "sk-..."

Standard library only, so any Python 3.8+ runs it (system Python or Blender's).
"""
import argparse
import base64
import datetime
import json
import os
import sys
import urllib.error
import urllib.request
import uuid

API = "https://api.openai.com/v1/images/"
DEFAULT_MODEL = "gpt-image-2.5-flare"
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def api_key():
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key and os.name == "nt":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                key = str(winreg.QueryValueEx(k, "OPENAI_API_KEY")[0]).strip()
        except OSError:
            key = ""
    return key


def post_json(path, key, body):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode("utf-8"), method="POST",
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    return send(req)


def post_form(path, key, fields, files):
    """multipart/form-data: fields {name: text}, files [(field name, file name, bytes, mime)]."""
    bd = "----bopis" + uuid.uuid4().hex
    out = []
    for k, v in fields.items():
        out.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (bd, k, v)).encode("utf-8"))
    for (field, fname, data, mime) in files:
        out.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"; filename=\"%s\"\r\nContent-Type: %s\r\n\r\n"
                    % (bd, field, fname, mime)).encode("utf-8"))
        out.append(data)
        out.append(b"\r\n")
    out.append(("--%s--\r\n" % bd).encode("utf-8"))
    req = urllib.request.Request(API + path, data=b"".join(out), method="POST",
                                 headers={"Authorization": "Bearer " + key,
                                          "Content-Type": "multipart/form-data; boundary=" + bd})
    return send(req)


def send(req):
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf-8", "replace")
        try:
            msg = json.loads(text).get("error", {}).get("message", text)
        except ValueError:
            msg = text
        sys.exit("[ImageGen] the API refused the request (HTTP %d): %s" % (e.code, msg[:600]))
    except urllib.error.URLError as e:
        sys.exit("[ImageGen] could not reach the API: %s" % e.reason)


def mime_of(path):
    ext = os.path.splitext(path)[1].lower()
    return {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}.get(ext, "image/png")


def main():
    ap = argparse.ArgumentParser(description="Generate pictures with OpenAI's Images API.")
    ap.add_argument("prompt", nargs="?", help="what to draw")
    ap.add_argument("--name", default="image", help="file name stem for the results")
    ap.add_argument("--n", type=int, default=1, help="how many pictures (default 1)")
    ap.add_argument("--size", default="1024x1024", help="1024x1024, 1536x1024, 1024x1536 or auto")
    ap.add_argument("--quality", default="medium", choices=["low", "medium", "high", "auto"])
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--background", default=None, choices=["transparent", "opaque", "auto"],
                    help="transparent gives a PNG with alpha (decals, cut-outs)")
    ap.add_argument("--ref", action="append", default=[], help="a reference image to work from; may be given more than once")
    ap.add_argument("--out", default=None, help="output folder (default ArtSource/Generated/<today>)")
    ap.add_argument("--check", action="store_true", help="only say whether the key is set; sends nothing")
    a = ap.parse_args()

    key = api_key()
    if a.check:
        print("[ImageGen] key: %s" % ("found" if key else "NOT SET (setx OPENAI_API_KEY \"sk-...\", then open a new terminal)"))
        return 0 if key else 1
    if not key:
        sys.exit("[ImageGen] no OPENAI_API_KEY in the environment. Set it with:  setx OPENAI_API_KEY \"sk-...\"")
    if not a.prompt:
        ap.error("a prompt is needed")
    if not 1 <= a.n <= 8:
        ap.error("--n must be 1 to 8")

    out = a.out or os.path.join(ROOT, "ArtSource", "Generated", datetime.date.today().isoformat())
    os.makedirs(out, exist_ok=True)

    if a.ref:
        fields = {"model": a.model, "prompt": a.prompt, "n": str(a.n), "size": a.size, "quality": a.quality}
        if a.background:
            fields["background"] = a.background
        files = []
        for p in a.ref:
            if not os.path.isfile(p):
                sys.exit("[ImageGen] reference not found: %s" % p)
            with open(p, "rb") as fh:
                files.append(("image[]", os.path.basename(p), fh.read(), mime_of(p)))
        res = post_form("edits", key, fields, files)
    else:
        body = {"model": a.model, "prompt": a.prompt, "n": a.n, "size": a.size, "quality": a.quality}
        if a.background:
            body["background"] = a.background
        res = post_json("generations", key, body)

    data = res.get("data") or []
    if not data:
        sys.exit("[ImageGen] the API returned no pictures: %s" % json.dumps(res)[:400])
    made = []
    for i, d in enumerate(data):
        stem, k = a.name, i
        while os.path.exists(os.path.join(out, "%s_%d.png" % (stem, k))):        # never overwrite an earlier result
            k += 1
        path = os.path.join(out, "%s_%d.png" % (stem, k))
        if d.get("b64_json"):
            raw = base64.b64decode(d["b64_json"])
        elif d.get("url"):
            with urllib.request.urlopen(d["url"], timeout=300) as r:
                raw = r.read()
        else:
            continue
        with open(path, "wb") as fh:
            fh.write(raw)
        with open(os.path.splitext(path)[0] + ".json", "w", encoding="utf-8") as fh:
            json.dump({"prompt": a.prompt, "revised_prompt": d.get("revised_prompt"), "model": a.model, "size": a.size,
                       "quality": a.quality, "background": a.background, "refs": a.ref, "usage": res.get("usage"),
                       "created": datetime.datetime.now().isoformat(timespec="seconds")}, fh, indent=2)
        made.append(path)
    for p in made:
        print("[ImageGen] wrote %s" % os.path.relpath(p, ROOT).replace("\\", "/"))
    if res.get("usage"):
        print("[ImageGen] usage: %s" % json.dumps(res["usage"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
