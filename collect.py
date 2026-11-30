from calendar import timegm
from datetime import datetime, timedelta, timezone

import feedparser

from sources import DAILY_SOURCES


def is_fresh(entry, hours=48):
    t = entry.get("published_parsed") or entry.get("updated_parsed")
    if not t:
        return False
    published = datetime.fromtimestamp(timegm(t), timezone.utc)
    return published > datetime.now(timezone.utc) - timedelta(hours=hours)


def collect(sources=DAILY_SOURCES, hours=48):
    items = []
    for name, url in sources.items():
        try:
            feed = feedparser.parse(url)
            for e in feed.entries:
                if is_fresh(e, hours):
                    items.append({
                        "source": name,
                        "title": e.title,
                        "link": e.link,
                        "summary": e.get("summary", "")[:600],
                    })
        except Exception as err:
            print(f"{name} fail hua: {err}")
    return items


if __name__ == "__main__":
    items = collect()
    for name in DAILY_SOURCES:
        count = sum(1 for i in items if i["source"] == name)
        print(f"{name}: {count}")