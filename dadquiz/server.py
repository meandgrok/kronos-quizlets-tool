#!/usr/bin/env python3
"""DADQUIZ - kronos.dad - 'Doing and Done'. Notice what you did; gold stars only get added.

Each activity is one chip plus one journal rosedoc:
  store/activities-<binid>.rosebin/<date>_<time>_<slug>-<id>.chip   status, times, picks, stars (data)
  store/journal/<date>_<time>_<slug>.rosedoc/                        intent, what I did, how it went, proud of (words)
Both are written at start and updated at done, set down, carry over and pick up.
stars.yaml (beside this file) holds the editable star rules.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import kronos_paper as kp

ROOT = Path(__file__).resolve().parent
WWW = ROOT / "rom"
STARS = ROOT / "stars.yaml"
HOST = os.environ.get("DADQUIZ_HOST", "127.0.0.1")
PORT = int(os.environ.get("DADQUIZ_PORT", "43352"))
SKU = "kronos.dad"
STORE = kp.Store(Path(os.environ.get("DADQUIZ_STORE", str(ROOT / "store"))), sku=SKU, index_name="dadquiz",
                 bin_slug="activities", bin_name="activities", chip_schema="kronos.dad.chip.v1")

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
HOW = ("smooth", "bumpy", "messy", "surprising")
EFFORT = ("light", "steady", "big")
DIFFICULTY = ("easy", "medium", "hard")


def text(raw, limit=4000) -> str:
    return str(raw or "").replace("\r\n", "\n").strip()[:limit]


def one_of(raw, allowed) -> str:
    s = text(raw, 40).lower()
    return s if s in allowed else ""


def rules() -> dict:
    data = kp.load(STARS) or {}
    bonus = data.get("bonus") or {}
    return {"always": int(data.get("always", 1) or 0),
            "bonus": {str(k): int(v or 0) for k, v in bonus.items()},
            "cap": int(data.get("cap", 3) or 0)}


def duration(a: dt.datetime, b: dt.datetime) -> str:
    mins = max(0, int((b - a).total_seconds() // 60))
    h, m = divmod(mins, 60)
    return f"{h}h{m:02d}m" if h else f"{m}m"


def get(cid: str):
    found = STORE.find(cid)
    if not found:
        raise ValueError("no such activity")
    return found


def rosedoc_path(chip: dict) -> Path:
    return STORE.root / str(chip.get("rosedoc") or "")


def sections_of(chip: dict) -> dict:
    try:
        return kp.read_sections((rosedoc_path(chip) / "file.md").read_text(encoding="utf-8"))
    except OSError:
        return {}


FRONT_KEYS = ("started", "done", "duration", "status", "stars", "star_reasons", "how_it_went", "effort",
              "difficulty", "carried_to", "moon_phase", "sun_sign")


def write_page(chip: dict, secs: dict) -> None:
    front = {"title": chip.get("activity")}
    for k in FRONT_KEYS:
        v = chip.get(k)
        if v not in (None, "", [], False):
            front[k] = v
    md = kp.page(front, [
        ("activity", chip.get("activity", "")),
        ("intent", secs.get("intent", "")),
        ("what I did", secs.get("what I did", "")),
        ("how it went", secs.get("how it went", "")),
        ("proud of", secs.get("proud of", "")),
        ("set down", secs.get("set down", "")),
    ])
    started = kp.parse_stamp(chip.get("started")) or kp.now()
    STORE.write_rosedoc(rosedoc_path(chip), crate=str(chip.get("crate")), title=str(chip.get("activity")),
                        created=str(chip.get("started")), page=md, at=int(started.timestamp()),
                        io_fields=[kp.field("chip", chip.get("id")), kp.field("status", chip.get("status")),
                                   kp.field("stars", chip.get("stars", 0)), kp.field("moon phase", chip.get("moon_phase")),
                                   kp.field("sun sign", chip.get("sun_sign"))])


def view(path: Path, chip: dict) -> dict:
    secs = sections_of(chip)
    out = {k: chip.get(k) for k in ("id", "activity", "started", "done", "duration", "status", "stars",
                                    "star_reasons", "how_it_went", "effort", "difficulty", "carried_to",
                                    "carried_over", "came_back", "set_down_at", "moon_phase", "sun_sign")}
    out["id"] = str(chip.get("id") or kp.tail_id(path))
    out["intent"] = secs.get("intent", "")
    out["proud_of"] = secs.get("proud of", "")
    return out


# ---------- actions ----------

def start(body: dict) -> dict:
    activity = text(body.get("activity"), 200)
    if not activity:
        raise ValueError("what are you starting?")
    t = kp.now()
    name = kp.entry_name(t, activity)
    rd = STORE.free_rosedoc(name)
    chip = {"activity": activity, "started": kp.stamp(t), "status": "doing", "stars": 0,
            "moon_phase": kp.moon_phase(t), "sun_sign": kp.sun_sign(t),
            "rosedoc": rd.relative_to(STORE.root).as_posix(), "crate": kp.mint_crate()}
    cid, path = STORE.add_chip(name, chip)
    chip = kp.load(path)
    write_page(chip, {"intent": text(body.get("intent"), 1000)})
    return {"ok": True, "item": view(path, chip)}


def award(chip: dict, proud: str) -> tuple[int, list[str]]:
    r = rules()
    reasons = ["done"] if r["always"] else []
    stars = r["always"]
    b = r["bonus"]
    checks = {
        "carried over": bool(chip.get("carried_over")),
        "hard or big": chip.get("difficulty") == "hard" or chip.get("effort") == "big",
        "came back": bool(chip.get("came_back")),
        "proud of": bool(proud),
    }
    for name, hit in checks.items():
        if hit and b.get(name):
            stars += b[name]
            reasons.append(name)
    if r["cap"]:
        stars = min(stars, r["cap"])
    return stars, reasons


def done(body: dict) -> dict:
    path, chip = get(text(body.get("id"), 8))
    if chip.get("status") == "done":
        raise ValueError("already done")
    t = kp.now()
    started = kp.parse_stamp(chip.get("started")) or t
    chip["status"] = "done"
    chip["done"] = kp.stamp(t)
    chip["duration"] = duration(started, t)
    chip["how_it_went"] = one_of(body.get("how"), HOW)
    chip["effort"] = one_of(body.get("effort"), EFFORT)
    chip["difficulty"] = one_of(body.get("difficulty"), DIFFICULTY)
    for k in ("how_it_went", "effort", "difficulty"):
        if not chip[k]:
            chip.pop(k)
    proud = text(body.get("proud"), 500)
    chip["stars"], chip["star_reasons"] = award(chip, proud)
    STORE.save_chip(path, chip)
    secs = sections_of(chip)
    secs["what I did"] = text(body.get("did"), 4000) or str(chip.get("activity"))
    secs["how it went"] = text(body.get("how_line"), 500)
    secs["proud of"] = proud
    write_page(chip, secs)
    return {"ok": True, "item": view(path, chip)}


def set_down(body: dict) -> dict:
    path, chip = get(text(body.get("id"), 8))
    if chip.get("status") != "doing":
        raise ValueError("only an open activity can be set down")
    chip["status"] = "set down"
    chip["set_down_at"] = kp.stamp(kp.now())
    STORE.save_chip(path, chip)
    secs = sections_of(chip)
    why = text(body.get("why"), 500)
    if why:
        secs["set down"] = why
    write_page(chip, secs)
    return {"ok": True, "item": view(path, chip)}


def carry(body: dict) -> dict:
    path, chip = get(text(body.get("id"), 8))
    if chip.get("status") == "done":
        raise ValueError("already done")
    day = text(body.get("to"), 10)
    try:
        to = dt.date.fromisoformat(day)
    except ValueError:
        to = dt.date.today() + dt.timedelta(days=1)
    chip["carried_to"] = to.isoformat()
    chip["carried_over"] = True
    if chip.get("status") == "set down":
        chip["status"] = "doing"
        chip["came_back"] = True
    STORE.save_chip(path, chip)
    write_page(chip, sections_of(chip))
    return {"ok": True, "item": view(path, chip)}


def pick_up(body: dict) -> dict:
    path, chip = get(text(body.get("id"), 8))
    if chip.get("status") != "set down":
        raise ValueError("only a set-down activity can be picked back up")
    chip["status"] = "doing"
    chip["came_back"] = True
    STORE.save_chip(path, chip)
    write_page(chip, sections_of(chip))
    return {"ok": True, "item": view(path, chip)}


def listing() -> dict:
    items = [view(p, c) for p, c in STORE.chips()]
    items.sort(key=lambda x: str(x.get("started") or ""))
    return {"doing": [i for i in items if i["status"] == "doing"],
            "set_down": [i for i in items if i["status"] == "set down"]}


def shelf() -> dict:
    items = [view(p, c) for p, c in STORE.chips()]
    dones = [i for i in items if i["status"] == "done"]
    dones.sort(key=lambda x: str(x.get("done") or ""), reverse=True)
    t = kp.now()
    today = t.date()
    week0 = today - dt.timedelta(days=today.weekday())
    moon0 = kp.moon_start(t)
    by_day: dict[str, int] = {}
    tally = {"today": 0, "week": 0, "moon": 0, "total": 0}
    for i in dones:
        d = kp.parse_stamp(i.get("done"))
        n = int(i.get("stars") or 0)
        tally["total"] += n
        if not d:
            continue
        day = d.astimezone().date()
        by_day[day.isoformat()] = by_day.get(day.isoformat(), 0) + n
        if day == today:
            tally["today"] += n
        if day >= week0:
            tally["week"] += n
        if day >= moon0:
            tally["moon"] += n
    return {"tally": tally, "moon_since": moon0.isoformat(), "moon_phase": kp.moon_phase(t),
            "days": [{"day": k, "stars": v} for k, v in sorted(by_day.items(), reverse=True)][:14],
            "recent": dones[:20]}


POSTS = {"/api/start": start, "/api/done": done, "/api/setdown": set_down, "/api/carry": carry, "/api/pickup": pick_up}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(WWW), **k)

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _json(self, code: int, obj) -> None:
        raw = json.dumps(obj, ensure_ascii=False, default=str).encode("utf-8")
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
        if path == "/api/doing":
            return self._json(200, listing())
        if path == "/api/shelf":
            return self._json(200, shelf())
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        fn = POSTS.get(path)
        if not fn:
            return self._json(404, {"ok": False, "error": "not found"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}") if n else {}
        except (ValueError, UnicodeDecodeError):
            return self._json(400, {"ok": False, "error": "bad request"})
        try:
            return self._json(200, fn(body))
        except ValueError as e:
            return self._json(400, {"ok": False, "error": str(e)})


def main() -> int:
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"DADQUIZ - {SKU} - http://{HOST}:{PORT}/  store {STORE.root}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
