"""Collect publicly displayed track titles and vocalists, without accessing audio."""
import argparse
import html
import json
import re
import time
from pathlib import Path
from urllib.request import Request, urlopen

SOURCES = {
    "icrt": "https://www.icrt.com.tw/ajax/ajax_change_marquee.php",
    "asia927": "https://www.asiafm.com.tw/",
}


def get_text(url):
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; MagicClock metadata reader)", "Cache-Control": "no-cache"})
    with urlopen(req, timeout=15) as response:
        return response.read(3_000_000).decode("utf-8", errors="replace")


def clean(value):
    value = html.unescape(value)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", value)).strip()


def parse(station, raw):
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
