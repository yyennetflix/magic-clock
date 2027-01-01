"""Read ETtoday's focus page and retain only headline links and displayed time labels."""
import datetime as dt
import json
import pathlib
import re
import urllib.request
from html import unescape
from urllib.parse import quote, urljoin, urlparse

ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET = ROOT / "focus-news.json"
SOURCE = "https://www.ettoday.net/news/focus/" + quote("焦點新聞") + "/"

def strip_tags(value):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", value)).split())

def extract(page):
    # The publisher's primary focus-news list, not the unrelated sidebar.
    section = re.search(r'<!--part_pictxt_3 圖文列表 開始-->(.*?)<!--part_pictxt_3 圖文列表 結束-->', page, re.S)
    if not section:
        raise ValueError("Focus list not found")
    items, seen = [], set()
    for item in re.finditer(r'<h3[^>]*>(.*?)</h3>(.*?)<span class="date"[^>]*>(.*?)</span>', section.group(1), re.S):
        link = re.search(r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', item.group(1), re.S)
        if not link:
            continue
        address = urljoin(SOURCE, unescape(link.group(1)))
        parsed = urlparse(address)
        if parsed.scheme != "https" or not (parsed.hostname or "").endswith(".ettoday.net") or not re.match(r"^/news/(?:\d{8}/)?\d+(?:\.htm)?/?$", parsed.path):
            continue
        title, when = strip_tags(link.group(2)), strip_tags(item.group(3))
        if not title or address in seen:
            continue
        seen.add(address)
        items.append({"title":title, "url":address, "time":when})
        if len(items) == 12:
            break
    if len(items) < 3:
        raise ValueError("Too few headlines; keep the last successful snapshot")
    return items

def main():
    req = urllib.request.Request(SOURCE, headers={"User-Agent":"Mozilla/5.0 (compatible; MagicClock/1.3; personal news reader)"})
    with urllib.request.urlopen(req, timeout=20) as response:
        page = response.read().decode("utf-8")
    items = extract(page)
    try:
        previous = json.loads(TARGET.read_text())
    except (OSError, ValueError):
        previous = {}
    # No article text, summaries, or images are copied.
    data = {"source":SOURCE,"updated_at":dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),"items":items}
    if previous.get("items") != items:
        temp = TARGET.with_suffix(".tmp")
        temp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"))+"\n")
        temp.replace(TARGET)
    print("Focus headlines:", len(items))

if __name__ == "__main__":
    main()
