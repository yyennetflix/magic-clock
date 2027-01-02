"""Collect publicly displayed track titles and vocalists, without accessing audio."""
import argparse
import html
import json
import re
import time
from pathlib import Path
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from urllib.request import Request, urlopen

SOURCES = {
    "icrt": "https://www.icrt.com.tw/ajax/ajax_change_marquee.php",
    "asia927": "https://www.asiafm.com.tw/",
    "181-rnb": "https://www.181fm.com/get.php?s=181-rnb",
    "swiss-classic": "https://app-satr-prd-api.azurewebsites.net/api/v1/rsc/de/current",
    "rock-antenne": "https://www.antenne.de/webradio/rock-antenne",
}


def get_text(url):
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; MagicClock metadata reader)", "Cache-Control": "no-cache"})
    with urlopen(req, timeout=15) as response:
        if response.headers.get("Content-Type", "").lower().startswith(("audio/", "video/")):
            raise ValueError("not a text metadata response")
        return response.read(3_000_000).decode("utf-8", errors="replace")


def clean(value):
    value = html.unescape(value)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", value)).strip()


def track_record(title, artist, played_at=None, ended_at=None, role=None):
    if not isinstance(title, str) or not isinstance(artist, str):
        return None
    title, artist = clean(title), clean(artist)
    if not title or not artist or title.lower() in {"unknown", "n/a", "undefined", "music", "181.fm", "rock antenne"} or artist.lower() in {"unknown", "n/a", "unknown artist", "181.fm", "rock antenne"}:
        return None
    now = int(time.time())
    result = {"title": title[:160], "artist": artist[:120], "checked_at": now}
    if played_at is not None:
        if not now - 1800 <= played_at <= now + 60 and not (ended_at and played_at <= now and ended_at >= now - 1800):
            return None
        result["played_at"] = int(played_at)
    if ended_at is not None and played_at is not None and ended_at > played_at:
        result["ended_at"] = int(ended_at)
    if role:
        result["role"] = role
    return result


def parse(station, raw):
    if station == "181-rnb":
        data = json.loads(raw)
        if not isinstance(data, list) or not data:
            raise ValueError("missing 181.FM playlist")
        rows = [r for r in data if isinstance(r, dict) and isinstance(r.get("time"), (int, float))]
        if not rows:
            return None
        row = max(rows, key=lambda r: r["time"])
        return track_record(row.get("title"), row.get("artist"), played_at=row["time"] / 1000)
    if station == "swiss-classic":
        current = json.loads(raw)["channel"]["playingnow"]["current"]
        meta = current["metadata"]
        start = datetime.fromisoformat(current["time"].replace("Z", "+00:00")).timestamp()
        duration = float(current["duration"]) / 1000
        if not 0 < duration <= 14400:
            raise ValueError("invalid classical track duration")
        composer = meta.get("composer")
        return track_record(meta.get("title"), composer or meta.get("artist"), start, start + duration,
                            role="作曲家" if composer else "演奏者")
    if station == "rock-antenne":
        # Official main station playlist, local German broadcast clock.
        section = re.search(r'<ul\b[^>]*aria-label=["\']Playlist["\'][^>]*>(.*?)</ul>', raw, re.S | re.I)
        if not section:
            raise ValueError("missing ROCK ANTENNE playlist")
        row = re.search(r'<li\b[^>]*>(.*?)</li>', section.group(1), re.S | re.I)
        if not row:
            return None
        block = row.group(1)
        time_match = re.search(r'Gespielte Uhrzeit</span>\s*(\d{2}):(\d{2})', block)
        title = re.search(r'aria-label="Songtitel:\s*([^"]+)"', block)
        artist = re.search(r'aria-label="Künstlername:\s*([^"]+)"', block)
        if not (time_match and title and artist):
            raise ValueError("missing ROCK ANTENNE title or timestamp")
        local = datetime.now(ZoneInfo("Europe/Berlin"))
        played = local.replace(hour=int(time_match.group(1)), minute=int(time_match.group(2)), second=0, microsecond=0)
        if played > local + timedelta(minutes=1):
            played -= timedelta(days=1)
        return track_record(title.group(1), artist.group(1), played.timestamp())
    if station == "icrt":
        data = json.loads(raw)
        if "marquee_1" not in data:
            raise ValueError("missing ICRT metadata")
        value = clean(data["marquee_1"] or "")
        match = re.fullmatch(r"(.+?)\s+by\s+(.+)", value, flags=re.I)
    elif station == "asia927":
        match = re.search(r'id=["\']radioType94["\'][^>]*>\s*(?:<[^>]*>[^<]*</[^>]*>\s*)*?<span\b[^>]*class=["\'][^"\']*\bsong_name\b[^"\']*["\'][^>]*>(.*?)</span>', raw, re.S | re.I)
        if not match:
            # Limit fallback to the FM 92.7 channel, never a different station.
            raise ValueError("missing Asia FM 92.7 metadata")
        value = clean(match.group(1))
        match = re.fullmatch(r"(.+?)\s+[–—-]\s+(.+)", value)
    else:
        raise ValueError("unknown station")
    if not match:
        return None
    title, artist = (x.strip() for x in match.groups())
    if not title or not artist or title.lower() in {"unknown", "n/a", "i love asia fm"}:
        return None
    return {"title": title[:160], "artist": artist[:120], "checked_at": int(time.time())}


def update(output):
    try:
        data = json.loads(output.read_text(encoding="utf-8"))
        stations = data.get("stations", {})
        if not isinstance(stations, dict):
            stations = {}
    except (OSError, ValueError, AttributeError):
        stations = {}
    success = False
    for station, url in SOURCES.items():
        try:
            stations[station] = parse(station, get_text(url))
            print(f"{station}: {'track available' if stations[station] else 'no song published'}")
            success = True
        except Exception as exc:
            # Preserve the actual original checked_at on failures.
            print(f"{station}: {type(exc).__name__}: {exc}")
    if not success:
        raise SystemExit("No source successfully checked; previous data preserved")
    output.write_text(json.dumps({"stations": {k: stations.get(k) for k in SOURCES}}, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    update(ap.parse_args().output)
