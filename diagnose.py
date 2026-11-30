import feedparser
from sources import DAILY_SOURCES

for name, url in DAILY_SOURCES.items():
    feed = feedparser.parse(url)
    status = feed.get("status", "no status")
    total = len(feed.entries)
    print(f"\n{name}")
    print(f"  HTTP status: {status} | entries: {total} | bozo: {feed.bozo}")
    if total:
        e = feed.entries[0]
        print(f"  latest: {e.get('title', '')[:60]}")
        print(f"  date fields: published={e.get('published')} | updated={e.get('updated')}")