#!/usr/bin/env python3
"""MOMQUIZ - kronos.mom - 'mood of me'. One quizlet is one moment.

Each quizlet is written twice-over, split by kind (rosebin + rosedoc):
  store/quizlets-<binid>.rosebin/<date>_<time>_<texture>-<id>.chip   the picks (data)
  store/journal/<date>_<time>_<texture>.rosedoc/                      the three answers (words)
The chip names its rosedoc and crate; the rosedoc's meta.yaml io fields name the chip.
wheel.yaml (beside this file) holds the editable buckets, textures and gut picks.
"""

from __future__ import annotations

import json
import os
import re
import threading
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import kronos_paper as kp

ROOT = Path(__file__).resolve().parent
WWW = ROOT / "rom"
WHEEL = Path(os.environ.get("MOMQUIZ_WHEEL", str(ROOT / "wheel.yaml")))
HOST = os.environ.get("MOMQUIZ_HOST", "127.0.0.1")
PORT = int(os.environ.get("MOMQUIZ_PORT", "43351"))
SKU = "kronos.mom"
STORE = kp.Store(Path(os.environ.get("MOMQUIZ_STORE", str(ROOT / "store"))), sku=SKU, index_name="momquiz",
                 bin_slug="quizlets", bin_name="quizlets", chip_schema="kronos.mom.chip.v1")

# Skins. Looked up in order: DECK_BUILTIN_SKINS, a parent .mypi/skins folder (Surface
# layout, read only), Maker_CC/ROM_DECK/skins above the app (the Pocket ROM collection),
# then the bundled vendor/skins copy (standalone checkout). Nothing writes a .mypi/ folder.
def _skins_dir(start: Path) -> Path:
    env = os.environ.get("DECK_BUILTIN_SKINS", "").strip()
    if env:
        return Path(os.path.expandvars(os.path.expanduser(env)))
    for p in [start, *start.resolve().parents]:
        cand = p / ".mypi" / "skins"
        if (cand / "dsc_serve.py").is_file():
            return cand
    for p in [start, *start.resolve().parents]:
        cand = p / "Maker_CC" / "ROM_DECK" / "skins"
        if (cand / "dsc_serve.py").is_file():
            return cand
    bundled = start / "vendor" / "skins"
    if (bundled / "dsc_serve.py").is_file():
        return bundled
    return Path()


_SK = _skins_dir(ROOT)
if _SK.is_dir() and str(_SK) not in sys.path:
    sys.path.insert(0, str(_SK))
try:
    import dsc_serve as _dsc_serve
except ImportError:
    _dsc_serve = None


def wheel() -> dict:
    data = kp.load(WHEEL) or {}
    out = {}
    for name, b in (data.get("buckets") or {}).items():
        if not isinstance(b, dict):
            continue
        out[str(name)] = {
            "textures": [str(x) for x in (b.get("textures") or [])],
            "pick_type": str(b.get("pick_type") or ""),
            "picks": [str(x) for x in (b.get("picks") or [])],
        }
    return {"buckets": out}


def text(raw, limit=4000) -> str:
    return str(raw or "").replace("\r\n", "\n").strip()[:limit]


def save_quizlet(body: dict) -> dict:
    w = wheel()["buckets"]
    bucket = text(body.get("bucket"), 60)
    texture = text(body.get("texture"), 60)
    pick = text(body.get("pick"), 60)
    if bucket not in w:
        raise ValueError("pick a mood bucket")
    if not texture:
        raise ValueError("pick a texture")
    if not pick:
        raise ValueError("make a gut pick")
    pick_type = w[bucket]["pick_type"]
    t = kp.now()
    when = kp.stamp(t)
    name = kp.entry_name(t, texture)
    moon, sun = kp.moon_phase(t), kp.sun_sign(t)
    crate = kp.mint_crate()
    rd = STORE.free_rosedoc(name)
    rel = rd.relative_to(STORE.root).as_posix()
    cid, chip_path = STORE.add_chip(name, {
        "when": when, "bucket": bucket, "texture": texture, "pick_type": pick_type, "pick": pick,
        "moon_phase": moon, "sun_sign": sun, "rosedoc": rel, "crate": crate,
    })
    front = {"title": f"{texture} - {t:%Y-%m-%d %H:%M}", "when": when, "bucket": bucket, "texture": texture,
             "pick_type": pick_type, "pick": pick, "moon_phase": moon, "sun_sign": sun}
    md = kp.page(front, [
        ("happening right now", text(body.get("now"))),
        ("just finished", text(body.get("finished"))),
        ("wanted to do next", text(body.get("next"))),
    ])
    STORE.write_rosedoc(rd, crate=crate, title=front["title"], created=when, page=md, at=int(t.timestamp()),
                        io_fields=[kp.field("chip", cid), kp.field("bucket", bucket), kp.field("texture", texture),
                                   kp.field("pick", pick), kp.field("moon phase", moon), kp.field("sun sign", sun)])
    return {"ok": True, "id": cid, "chip": chip_path.relative_to(STORE.root).as_posix(), "rosedoc": rel}


# ---------- 'my word isn't here': append a texture to wheel.yaml, keeping its layout ----------

WHEEL_LOCK = threading.Lock()
PLAIN_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 '\-]*$")


def clean_word(raw) -> str:
    w = " ".join(str(raw or "").split())[:60].strip()
    if not w:
        raise ValueError("type a word")
    return w


def yaml_word(w: str) -> str:
    if PLAIN_RE.fullmatch(w) and w.lower() not in {"yes", "no", "true", "false", "on", "off", "null", "y", "n"}:
        return w
    return "'" + w.replace("'", "''") + "'"


def add_texture(body: dict) -> dict:
    """Append one word to buckets.<bucket>.textures by editing only that line of wheel.yaml."""
    bucket = text(body.get("bucket"), 60)
    word = clean_word(body.get("word"))
    with WHEEL_LOCK:
        w = wheel()["buckets"]
        if bucket not in w:
            raise ValueError("pick a mood bucket")
        if word.lower() in (x.lower() for x in w[bucket]["textures"]):
            return {"ok": True, "word": word, "added": False}
        lines = WHEEL.read_text(encoding="utf-8-sig").split("\n")
        head = re.compile(r"^(\s+)" + re.escape(bucket) + r"\s*:\s*(#.*)?$")
        start = next((i for i, ln in enumerate(lines) if head.match(ln)), None)
        if start is None:
            raise ValueError("bucket not found in wheel.yaml")
        indent = len(head.match(lines[start]).group(1))
        tex = re.compile(r"^(\s+textures\s*:\s*\[)(.*?)(\]\s*(#.*)?)$")
        for i in range(start + 1, len(lines)):
            ln = lines[i]
            if ln.strip() and not ln.lstrip().startswith("#") and len(ln) - len(ln.lstrip()) <= indent:
                break
            m = tex.match(ln)
            if m:
                inner = m.group(2).rstrip()
                lines[i] = m.group(1) + (inner + ", " if inner else "") + yaml_word(word) + m.group(3)
                kp.write_text(WHEEL, "\n".join(lines))
                if word not in wheel()["buckets"][bucket]["textures"]:
                    raise ValueError("wheel.yaml did not take the word")
                return {"ok": True, "word": word, "added": True}
        raise ValueError("textures list for that bucket is not a one-line [ ] list")


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(WWW), **k)

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _json(self, code: int, obj) -> None:
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = urlparse(self.path).path
        if _dsc_serve is not None and path.startswith("/skins/") and _dsc_serve.try_serve(self, path, start=_SK):
            return
        if path == "/api/health":
            return self._json(200, {"ok": True, "sku": SKU})
        if path == "/api/wheel":
            return self._json(200, wheel())
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}") if n else {}
        except (ValueError, UnicodeDecodeError):
            return self._json(400, {"ok": False, "error": "bad request"})
        if path == "/api/quizlet":
            try:
                return self._json(200, save_quizlet(body))
            except ValueError as e:
                return self._json(400, {"ok": False, "error": str(e)})
        if path == "/api/texture":
            try:
                return self._json(200, add_texture(body))
            except (ValueError, OSError) as e:
                return self._json(400, {"ok": False, "error": str(e)})
        return self._json(404, {"ok": False, "error": "not found"})


def main() -> int:
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"MOMQUIZ - {SKU} - http://{HOST}:{PORT}/  store {STORE.root}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
