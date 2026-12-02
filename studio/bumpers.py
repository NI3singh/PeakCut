"""The private intro and outro videos a person can put around every new clip."""
import json
import math
import os
import re
import threading
from contextlib import contextmanager
from pathlib import Path

from . import config, ctx, media

SLOTS = ("intro", "outro")
_FILE = re.compile(r"[0-9a-f]{24}\.[a-z0-9]{2,4}")
_lock = threading.RLock()
_busy = {}


def _dir() -> Path:
    d = config.user_dir(ctx.uid()) / "bumpers"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _blank() -> dict:
    return {"enabled": False, "file": "", "name": "", "duration": 0.0, "version": ""}


def _read() -> dict:
    try:
        saved = json.loads((_dir() / "settings.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        saved = {}
    out = {}
    for slot in SLOTS:
        item = saved.get(slot) if isinstance(saved, dict) else {}
        item = item if isinstance(item, dict) else {}
        try:
            duration = float(item.get("duration") or 0)
        except (TypeError, ValueError):
            duration = 0.0
        out[slot] = {
            "enabled": bool(item.get("enabled")),
            "file": str(item.get("file") or ""),
            "name": str(item.get("name") or "")[:160],
            "duration": duration,
            "version": str(item.get("version") or "")[:24],
        }
    return out


def _write(data: dict):
    tmp = _dir() / "settings.json.tmp"
    tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
    os.replace(tmp, _dir() / "settings.json")


def _path(slot: str, item: dict) -> Path:
    name = str(item.get("file") or "")
    if slot not in SLOTS or not _FILE.fullmatch(name):
        raise RuntimeError(f"The {slot} video is missing. Add it again in Settings, Clip Assembly, or turn it off.")
    path = _dir() / slot / name
    if not path.is_file():
        raise RuntimeError(f"The {slot} video is missing. Add it again in Settings, Clip Assembly, or turn it off.")
    return path


def public() -> dict:
    data = _read()
    out = {}
    for slot in SLOTS:
        item = data[slot]
        try:
            _path(slot, item)
            present = True
        except RuntimeError:
            present = False
        out[slot] = {
            "enabled": item["enabled"],
            "has_video": present,
            "name": item["name"],
            "duration": round(item["duration"], 2),
            "version": item["version"],
            "preview": f"/api/bumpers/{slot}/media?v={item['version']}" if present else "",
        }
    return out


def set_enabled(slot: str, enabled: bool) -> dict:
    if slot not in SLOTS:
        raise ValueError("Pick intro or outro.")
    with _lock:
        data = _read()
        if enabled:
            _path(slot, data[slot])
        data[slot]["enabled"] = bool(enabled)
        _write(data)
    return public()


def attach(slot: str, source: Path, filename: str) -> dict:
    if slot not in SLOTS:
        raise ValueError("Pick intro or outro.")
    info = media.probe(source, require_audio=False)
    duration = float(info["duration"])
    if not math.isfinite(duration) or duration < 0.05:
        raise ValueError("This video is too short to use as an intro or outro.")
    version = os.urandom(12).hex()
    dest = _dir() / slot / f"{version}{source.suffix.lower()}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    os.replace(source, dest)
    with _lock:
        data = _read()
        data[slot] = {"enabled": True, "file": dest.name, "name": Path(filename).name[:160],
                      "duration": duration, "version": version}
        _write(data)
        _cleanup(data)
    return public()


def remove(slot: str) -> dict:
    if slot not in SLOTS:
        raise ValueError("Pick intro or outro.")
    with _lock:
        data = _read()
        data[slot] = _blank()
        _write(data)
        _cleanup(data)
    return public()


def media_path(slot: str) -> Path:
    if slot not in SLOTS:
        raise ValueError("Pick intro or outro.")
    return _path(slot, _read()[slot])


@contextmanager
def rendering():
    """Hold one version of each enabled video for a whole render, even if it is replaced meanwhile."""
    selected = []
    with _lock:
        data = _read()
        for slot in SLOTS:
            item = data[slot]
            if not item["enabled"]:
                continue
            path = _path(slot, item)
            selected.append({"slot": slot, "path": path, "duration": item["duration"],
                             "version": item["version"], "audio": media.probe(path, require_audio=False)["audio"]})
        for item in selected:
            key = str(item["path"].resolve())
            _busy[key] = _busy.get(key, 0) + 1
    try:
        yield selected
    finally:
        with _lock:
            for item in selected:
                key = str(item["path"].resolve())
                _busy[key] = max(0, _busy.get(key, 1) - 1)
                if not _busy[key]:
                    _busy.pop(key, None)
            _cleanup(_read())


def _cleanup(data: dict):
    keep = {str((_dir() / slot / data[slot]["file"]).resolve()) for slot in SLOTS if data[slot]["file"]}
    for slot in SLOTS:
        folder = _dir() / slot
        if not folder.is_dir():
            continue
        for path in folder.iterdir():
            if path.is_file() and str(path.resolve()) not in keep and str(path.resolve()) not in _busy:
                try:
                    path.unlink()
                except OSError:
                    pass
