#!/usr/bin/env python3
"""Fetch the Kansas bill list once. Standard library only.

Reads the official RSS feed and bill_status API (no key). At most one request
every 3 seconds. Writes data/ks/bills.json. Does not commit.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

RSS_URL = "https://kslegislature.gov/feeds/rss/bills/"
API_URL = "https://kslegislature.gov/api/v1/bill_status/"
OUT = Path("data/ks/bills.json")
WAIT = 3
UA = "Bill-Watch/1 (https://github.com/RuntimeRepublic/Bill-Watch)"

_last = 0.0


def fetch(url: str) -> bytes:
    global _last
    now = time.monotonic()
    gap = WAIT - (now - _last)
    if _last and gap > 0:
        time.sleep(gap)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
    except urllib.error.URLError as e:
        raise SystemExit(f"could not read {url}: {e}") from e
    _last = time.monotonic()
    return data


def rss_items(xml_bytes: bytes) -> dict[str, dict]:
    root = ET.fromstring(xml_bytes)
    channel = root.find("channel")
    out: dict[str, dict] = {}
    if channel is None:
        return out
    for item in channel.findall("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        desc = (item.findtext("description") or "").strip()
        if not title:
            continue
        out[title] = {"bill": title, "title": desc, "link": link, "latest_action": ""}
    return out


def api_bills() -> list[dict]:
    url = API_URL
    rows: list[dict] = []
    seen: set[str] = set()
    while url:
        if url in seen:
            break
        seen.add(url)
        payload = json.loads(fetch(url).decode("utf-8"))
        for raw in payload.get("results") or []:
            name = (raw.get("NAME") or "").strip()
            billno = (raw.get("BILLNO") or "").strip()
            if not name and billno:
                name = billno
            title = (raw.get("SHORTTITLE") or raw.get("LONGTITLE") or "").strip()
            history = raw.get("HISTORY") or []
            latest = ""
            if history and isinstance(history[0], dict):
                latest = (history[0].get("status") or "").strip()
            if not latest:
                latest = (raw.get("STATUS") or "").strip()
            link = f"https://kslegislature.gov/bills/{billno}/" if billno else ""
            rows.append(
                {
                    "bill": name,
                    "title": title,
                    "latest_action": latest,
                    "link": link,
                }
            )
        nxt = payload.get("next")
        url = nxt if isinstance(nxt, str) and nxt else ""
    return rows


def merge(api_rows: list[dict], rss: dict[str, dict]) -> list[dict]:
    by_bill = {r["bill"]: r for r in api_rows if r.get("bill")}
    for bill, item in rss.items():
        if bill not in by_bill:
            by_bill[bill] = {
                "bill": bill,
                "title": item.get("title") or "",
                "latest_action": item.get("latest_action") or "",
                "link": item.get("link") or "",
            }
        else:
            if not by_bill[bill].get("title") and item.get("title"):
                by_bill[bill]["title"] = item["title"]
            if not by_bill[bill].get("link") and item.get("link"):
                by_bill[bill]["link"] = item["link"]
    return [by_bill[k] for k in sorted(by_bill, key=lambda s: (s.split()[0] if s.split() else s, s))]


def main() -> int:
    rss = rss_items(fetch(RSS_URL))
    bills = merge(api_bills(), rss)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(bills, indent=2, ensure_ascii=False) + "\n"
    old = OUT.read_text(encoding="utf-8") if OUT.exists() else None
    if old == text:
        print(f"unchanged {OUT} ({len(bills)} bills)")
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT} ({len(bills)} bills)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
