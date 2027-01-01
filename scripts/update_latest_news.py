"""Read ETtoday's latest-news list; retain headline links and publisher times only."""
import datetime as dt
import json
import pathlib
import re
import urllib.request
from html import unescape
from urllib.parse import urljoin, urlparse

ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET = ROOT / "latest-news.json"
SOURCE = "https://www.ettoday.net/news/news-list.htm"


def strip_tags(value):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", value)).split())


def extract(page):
    # Only the publisher's chronological primary list, never the related/sidebar lists.
    section = re.search(r"<!--\s*part_list_2 文字列表 開始\s*-->(.*?)<!--\s*part_list_2 文字列表 結束\s*-->", page, re.S)
    if not section:
        raise ValueError("Latest news list not found")
    items, seen = [], set()
    for item in re.findall(r"<h3\b[^>]*>(.*?)</h3>", section.group(1), re.S):
        date = re.search(r'<span\b[^>]*class=["\']date["\'][^>]*>(.*?)</span>', item, re.S)
        link = re.search(r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', item, re.S)
        if not date or not link:
            continue
        address = urljoin(SOURCE, unescape(link.group(1)))
        parsed = urlparse(address)
        if (parsed.scheme != "https"
            or not re.fullmatch(r"[a-z0-9-]+\.ettoday\.net", parsed.netloc)
            or not re.fullmatch(r"/(?:news/(?:\d{8}/)?\d+(?:\.htm)?|article/\d+\.htm)/?", parsed.path)):
            continue
        # Keep canonical article URL and real publication date shown by ETtoday.
        address = f"https://{parsed.netloc}{parsed.path}"
        title, when = strip_tags(link.group(2)), strip_tags(date.group(1))
        try:
            dt.datetime.strptime(when, "%Y/%m/%d %H:%M")
        except ValueError:
            continue
        if not title or address in seen:
            continue
        seen.add(address)
        items.append({"title": title, "url": address, "time": when})
        if len(items) == 12:
            break
    if len(items) < 3:
        raise ValueError("Too few latest headlines; keep the last successful snapshot")
    return sorted(items, key=lambda item: item["time"], reverse=True)


def main():
    req = urllib.request.Request(SOURCE, headers={"User-Agent": "Mozilla/5.0 (compatible; MagicClock/1.4; personal news reader)", "Cache-Control": "no-cache", "Pragma": "no-cache"})
    with urllib.request.urlopen(req, timeout=20) as response:
        page = response.read().decode("utf-8")
    items = extract(page)
    try:
        previous = json.loads(TARGET.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        previous = {}
    data = {"source": SOURCE, "updated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "items": items}
    # Publish a successful check even if all headlines are unchanged, so the
    # UI can distinguish "no new article" from a delayed backend schedule.
    # Suppress repeated runs within eight minutes if the article list is unchanged.
    try:
        checked_at = dt.datetime.fromisoformat(previous.get("updated_at", ""))
        old_check = (dt.datetime.now(dt.timezone.utc) - checked_at).total_seconds() >= 8 * 60
    except (TypeError, ValueError):
        old_check = True
    if previous.get("source") != SOURCE or previous.get("items") != items or old_check:
        temp = TARGET.with_suffix(".tmp")
        temp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        temp.replace(TARGET)
    print("Latest headlines:", len(items))


if __name__ == "__main__":
    main()
