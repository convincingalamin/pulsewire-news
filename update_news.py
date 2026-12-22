"""Fetch public RSS headlines. Preserve previous data if every feed fails."""
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlparse

FEEDS = [
    ("World", "BBC News", "https://feeds.bbci.co.uk/news/world/rss.xml"),
    ("Business", "BBC News", "https://feeds.bbci.co.uk/news/business/rss.xml"),
    ("Technology", "BBC News", "https://feeds.bbci.co.uk/news/technology/rss.xml"),
    ("Science", "BBC News", "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml"),
    ("Culture", "BBC News", "https://feeds.bbci.co.uk/news/entertainment_and_arts/rss.xml"),
    ("World", "NPR", "https://feeds.npr.org/1004/rss.xml"),
]

def fetch(category, source, url):
    req = urllib.request.Request(url, headers={"User-Agent": "PulseWire/1.0 RSS reader"})
    with urllib.request.urlopen(req, timeout=15) as response:
        data = response.read(5_000_001)
    if len(data) > 5_000_000:
        raise ValueError("Feed too large")
    root = ET.fromstring(data)
    result = []
    for item in root.findall(".//item")[:12]:
        title = re.sub(r"\s+", " ", item.findtext("title", "")).strip()
        link = item.findtext("link", "").strip()
        if not title or urlparse(link).scheme not in ("http", "https"):
            continue
        try:
            date = parsedate_to_datetime(item.findtext("pubDate", "")).astimezone(timezone.utc)
            published = date.isoformat()
        except (ValueError, TypeError, AttributeError, OverflowError):
            published = ""
        result.append(dict(title=title[:300], url=link, source=source, category=category, published=published))
    return result

def main():
    groups = []
    for category, source, url in FEEDS:
        try:
            groups.append(fetch(category, source, url))
        except Exception as exc:
            print(f"Feed unavailable: {url}: {exc}")
    # Interleave feeds to give each section visibility in the briefing.
    stories, seen = [], set()
    for index in range(max(map(len, groups), default=0)):
        for group in groups:
            if index >= len(group):
                continue
            story = group[index]
            key = story["title"].casefold()
            if key not in seen:
                seen.add(key)
                stories.append(story)
    if not stories:
        raise SystemExit("No feeds succeeded; existing news.json preserved.")
    output = {"demo": False, "updated": datetime.now(timezone.utc).isoformat(), "stories": stories}
    Path("news.json").write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Published {len(stories)} headlines.")

if __name__ == "__main__":
    main()
