import snscrape.modules.twitter as sntwitter
from datetime import datetime, timedelta

def fetch_x_mentions(keyword, limit=10):
    tweets = []

    query = f'{keyword} lang:en'

    for i, tweet in enumerate(sntwitter.TwitterSearchScraper(query).get_items()):
        if i >= limit:
            break

        tweets.append({
            "title": tweet.content[:120],
            "text": tweet.content,
            "source": "X",
            "url": tweet.url,
            "author": tweet.user.username,
            "published": tweet.date.isoformat()
        })

    return tweets
