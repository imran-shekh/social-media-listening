import feedparser


from urllib.parse import quote_plus

def fetch_news_mentions(keyword: str):
    safe_keyword = quote_plus(keyword)  # ✅ FIX
    feed_url = f"https://news.google.com/rss/search?q={safe_keyword}"
    feed = feedparser.parse(feed_url)

    results = []

    for entry in feed.entries[:10]:
        results.append({
            "keyword": keyword,
            "title": entry.title,
            "source": entry.source.title if hasattr(entry, "source") else "Google News",
            "url": entry.link,
            "published_at": entry.published if hasattr(entry, "published") else "",
        })

    return results
