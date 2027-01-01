"""Refresh the personal Magic Clock dashboard with recent US daily closing prices."""
import datetime as dt
import json
import math
import pathlib
import time
import urllib.parse
import urllib.request
import urllib.error
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET = ROOT / "us-market.json"
SYMBOLS = ['^DJI', '^IXIC', '^GSPC', '^SOX', 'AAPL', 'MSFT', 'NVDA', 'AMZN', 'GOOGL', 'META', 'TSLA', 'AVGO', 'AMD', 'TSM', 'MU', 'PLTR', 'SPY', 'QQQ', 'VOO', 'VTI', 'SOXX', 'SMH', 'IWM', 'DIA']
NY = ZoneInfo("America/New_York")

def fetch(symbol):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/" + urllib.parse.quote(symbol, safe="") + "?interval=1d&range=2mo"
    request = urllib.request.Request(url, headers={"User-Agent": "MagicClock/1.3 (personal daily watchlist)", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=18) as response:
        data = json.load(response)["chart"]["result"][0]
    if data["meta"]["symbol"] != symbol:
        raise ValueError("symbol mismatch")
    now = dt.datetime.now(NY)
    # Do not label an incomplete trading session as a closing price.
    closes = {}
    for stamp, price in zip(data["timestamp"], data["indicators"]["quote"][0]["close"]):
        day = dt.datetime.fromtimestamp(stamp, NY).date()
        if day > now.date() or (day == now.date() and now.hour < 16):
            continue
        if price is not None and isinstance(price, (int, float)) and math.isfinite(price) and price > 0:
            closes[day.isoformat()] = round(price, 4)
    items = sorted(closes.items())[-21:]
    if len(items) < 2:
        raise ValueError("not enough trading days")
    return {"rows":[{"date": day, "price": price, "change":round(price - items[i-1][1], 4)} for i, (day, price) in enumerate(items) if i]}

def main():
    try:
        previous = json.loads(TARGET.read_text())
    except (OSError, ValueError):
        previous = {"symbols": {}}
    result = dict(previous.get("symbols", {}))
    successes = 0
    for sym in SYMBOLS:
        try:
            record = fetch(sym)
            old_rows = result.get(sym, {}).get("rows", [])
            if not old_rows or record["rows"][-1]["date"] >= old_rows[-1]["date"]:
                result[sym] = record
            successes += 1
            print(sym, record["rows"][-1]["date"], flush=True)
        except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
            print(sym, "unavailable:", str(exc), flush=True)
            if isinstance(exc, urllib.error.HTTPError) and exc.code in (401, 403, 429):
                print("Provider denied or rate-limited requests; stop until next run.", flush=True)
                break
        time.sleep(0.4)
    if not successes:
        raise SystemExit("No data retrieved; leaving last snapshot unchanged.")
    result = {symbol: result[symbol] for symbol in SYMBOLS if symbol in result}
    if result != previous.get("symbols"):
        updated = {"source":"Yahoo Finance historical daily bars", "updated_at":dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "symbols":result}
        temporary = TARGET.with_suffix(".tmp")
        temporary.write_text(json.dumps(updated, ensure_ascii=False, separators=(",", ":")) + "\n")
        temporary.replace(TARGET)

if __name__ == "__main__":
    main()
