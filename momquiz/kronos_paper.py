"""KRONOS paper helpers: chips in .rosebin folders, journal pages as .rosedoc folders.

Shared by MOMQUIZ (kronos.mom) and DADQUIZ (kronos.dad). Each rom keeps its own copy.

  store/<index>.yaml                       index: schema, sku, bins
  store/<slug>-<binid>.rosebin/
    bin.yaml                               bin id, name, dates, chip order
    <name>-<chipid>.chip                   one entry (YAML, data only, no narrative)
  store/journal/<name>.rosedoc/            one page per entry (the words)
    rosedoc.yaml  file.md  meta.yaml  cu-tags.yaml  cabinet.notes

Conventions follow the GTD chip store and the rosedoc format.
Writes are atomic (temp + replace). Files are UTF-8, no BOM.
"""

from __future__ import annotations

import datetime as dt
import math
import os
import re
import secrets
import sys
import threading
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent / "vendor"))
import yaml  # noqa: E402  (vendored PyYAML)

ID_RE = re.compile(r"^[0-9a-f]{8}$")
TAIL_RE = re.compile(r"-([0-9a-f]{8})$")
LOCK = threading.RLock()


# ---------- time, moon, sun (local + offline) ----------

def now() -> dt.datetime:
    return dt.datetime.now().astimezone().replace(microsecond=0)


def stamp(t: dt.datetime) -> str:
    return t.isoformat(timespec="seconds")


def parse_stamp(text: Any) -> dt.datetime | None:
    if isinstance(text, dt.datetime):
        return text if text.tzinfo else text.astimezone()
    try:
        got = dt.datetime.fromisoformat(str(text or "").strip())
    except ValueError:
        return None
    return got if got.tzinfo else got.astimezone()


SYNODIC = 29.530588853
# a known new moon: 2000-01-06 18:14 UTC
NEW_MOON = dt.datetime(2000, 1, 6, 18, 14, tzinfo=dt.timezone.utc)
PHASES = (
    "new moon", "waxing crescent", "first quarter", "waxing gibbous",
    "full moon", "waning gibbous", "last quarter", "waning crescent",
)


def moon_age(t: dt.datetime) -> float:
    days = (t - NEW_MOON).total_seconds() / 86400.0
    return days % SYNODIC


def moon_phase(t: dt.datetime) -> str:
    return PHASES[int(math.floor(moon_age(t) / SYNODIC * 8 + 0.5)) % 8]


def moon_start(t: dt.datetime) -> dt.date:
    """Local date of the new moon that began this lunar cycle."""
    return (t - dt.timedelta(days=moon_age(t))).astimezone().date()


SIGNS = (  # (month, day the sign starts, sign)
    (1, 20, "aquarius"), (2, 19, "pisces"), (3, 21, "aries"), (4, 20, "taurus"),
    (5, 21, "gemini"), (6, 21, "cancer"), (7, 23, "leo"), (8, 23, "virgo"),
    (9, 23, "libra"), (10, 23, "scorpio"), (11, 22, "sagittarius"), (12, 22, "capricorn"),
)


def sun_sign(t: dt.datetime) -> str:
    sign = "capricorn"
    for month, day, name in SIGNS:
        if (t.month, t.day) >= (month, day):
            sign = name
    return sign


# ---------- names and ids ----------

def mint(taken: set[str] | None = None) -> str:
    taken = taken or set()
    for _ in range(16):
        made = secrets.token_hex(4)
        if made not in taken:
            return made
    return secrets.token_hex(4)


def mint_crate() -> str:
    return "crate." + secrets.token_hex(8).upper()


def slug(text: Any, fallback: str = "x", limit: int = 40) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", str(text or "").lower()).strip("-")[:limit].strip("-")
    return s or fallback


def tail_id(path: Path) -> str:
    name = path.name
    for ext in (".rosebin", ".chip"):
        if name.endswith(ext):
            name = name[: -len(ext)]
    m = TAIL_RE.search(name)
    return m.group(1) if m else ""


def entry_name(t: dt.datetime, word: str) -> str:
    """date_time_word, the spec's file name shape: 2026-10-13_2033_livid"""
    return f"{t:%Y-%m-%d}_{t:%H%M}_{slug(word)}"


# ---------- YAML in/out ----------

class _Q(str):
    """Always single-quoted (ids)."""


class _Block(str):
    """Literal block scalar."""


class _Dumper(yaml.SafeDumper):
    pass


_Dumper.add_representer(_Q, lambda d, v: d.represent_scalar("tag:yaml.org,2002:str", str(v), style="'"))
_Dumper.add_representer(_Block, lambda d, v: d.represent_scalar("tag:yaml.org,2002:str", str(v), style="|"))


def q(v: Any) -> _Q:
    return _Q(str(v))


def dump(obj: Any) -> str:
    return yaml.dump(obj, Dumper=_Dumper, sort_keys=False, allow_unicode=True, default_flow_style=False, width=1000)


def load(path: Path) -> Any:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return None
    except (OSError, yaml.YAMLError) as e:
        sys.stderr.write(f"skip {path}: {e}\n")
        return None


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    os.replace(tmp, path)


def write_yaml(path: Path, obj: Any) -> None:
    write_text(path, dump(obj))


# ---------- store: index + one rosebin ----------

class Store:
    def __init__(self, root: Path, *, sku: str, index_name: str, bin_slug: str, bin_name: str, chip_schema: str):
        self.root = root
        self.sku = sku
        self.index = root / f"{index_name}.yaml"
        self.bin_slug = bin_slug
        self.bin_name = bin_name
        self.chip_schema = chip_schema
        self.journal = root / "journal"

    # the one bin this rom files into (made on first write)
    def bin_dir(self) -> Path:
        with LOCK:
            for p in sorted(self.root.glob(f"{self.bin_slug}-*.rosebin")):
                if p.is_dir() and tail_id(p):
                    return p
            bid = mint()
            path = self.root / f"{self.bin_slug}-{bid}.rosebin"
            path.mkdir(parents=True, exist_ok=True)
            t = stamp(now())
            write_yaml(path / "bin.yaml", {
                "schema": self.chip_schema.replace(".chip.", ".bin."),
                "id": q(bid), "name": self.bin_name, "created": t, "updated": t, "chips": [],
            })
            idx = load(self.index) or {}
            bins = [q(b) for b in (idx.get("bins") or [])]
            if bid not in bins:
                bins.append(q(bid))
            write_yaml(self.index, {"schema": self.chip_schema.replace(".chip.", "."), "sku": self.sku, "bins": bins})
            return path

    def chips(self) -> list[tuple[Path, dict]]:
        out = []
        for b in sorted(self.root.glob("*.rosebin")):
            for c in sorted(b.glob("*.chip")):
                data = load(c)
                if isinstance(data, dict) and data.get("chip") == self.chip_schema:
                    out.append((c, data))
        return out

    def find(self, cid: str) -> tuple[Path, dict] | None:
        if not ID_RE.fullmatch(str(cid or "")):
            return None
        for b in self.root.glob("*.rosebin"):
            for c in b.glob(f"*-{cid}.chip"):
                data = load(c)
                if isinstance(data, dict):
                    return c, data
        return None

    def add_chip(self, name: str, data: dict) -> tuple[str, Path]:
        with LOCK:
            b = self.bin_dir()
            taken = {tail_id(c) for c in b.glob("*.chip")}
            cid = mint(taken)
            path = b / f"{name}-{cid}.chip"
            body = {"chip": self.chip_schema, "id": q(cid)}
            body.update(data)
            write_yaml(path, body)
            meta = load(b / "bin.yaml") or {}
            order = [q(x) for x in (meta.get("chips") or [])]
            order.append(q(cid))
            meta["id"] = q(meta.get("id") or tail_id(b))
            meta["chips"] = order
            meta["updated"] = stamp(now())
            write_yaml(b / "bin.yaml", meta)
            return cid, path

    def save_chip(self, path: Path, data: dict) -> None:
        with LOCK:
            data = dict(data)
            data["id"] = q(data.get("id") or tail_id(path))
            write_yaml(path, data)

    # ---------- journal rosedocs ----------

    def free_rosedoc(self, name: str) -> Path:
        path = self.journal / f"{name}.rosedoc"
        n = 0
        while path.exists():
            n += 1
            path = self.journal / f"{name}-{chr(ord('a') + n)}.rosedoc"  # -b, -c ...
        return path

    def write_rosedoc(self, path: Path, *, crate: str, title: str, created: str,
                      page: str, io_fields: list[dict], at: int) -> None:
        with LOCK:
            path.mkdir(parents=True, exist_ok=True)
            if not (path / "rosedoc.yaml").exists():
                write_yaml(path / "rosedoc.yaml", {"rosedoc": 1, "crate": crate, "title": title, "created": created})
            write_text(path / "file.md", page)
            meta = load(path / "meta.yaml") or {}
            meta["io"] = {"fields": io_fields}
            tps = meta.get("tps") or {"stamps": [{"id": f"created-{at}", "title": "created", "at": at, "grain": "minute"}]}
            meta["tps"] = tps
            write_yaml(path / "meta.yaml", meta)
            if not (path / "cu-tags.yaml").exists():
                write_yaml(path / "cu-tags.yaml", {"next": 1, "thoughts": []})
            if not (path / "cabinet.notes").exists():
                write_text(path / "cabinet.notes", "")


def field(label: str, value: Any) -> dict:
    return {"type": "input", "label": label, "value": "" if value is None else str(value)}


def page(front: dict, sections: list[tuple[str, str]]) -> str:
    out = ["---", dump(front).rstrip("\n"), "---", ""]
    for head, text in sections:
        text = (text or "").strip()
        if not text:
            continue
        # a body line that is exactly ===== is saved as \===== (rosedoc escape rule)
        text = "\n".join("\\=====" if ln == "=====" else ln for ln in text.splitlines())
        out += [f"## {head}", text, ""]
    return "\n".join(out)


def read_sections(md: str) -> dict[str, str]:
    out: dict[str, str] = {}
    body = md
    if md.startswith("---"):
        parts = md.split("\n---", 1)
        body = parts[1].split("\n", 1)[1] if len(parts) > 1 and "\n" in parts[1] else ""
    head = None
    buf: list[str] = []
    for ln in body.splitlines():
        if ln.startswith("## "):
            if head:
                out[head] = "\n".join(buf).strip()
            head, buf = ln[3:].strip(), []
        elif head:
            buf.append(ln)
    if head:
        out[head] = "\n".join(buf).strip()
    return out
