from playwright.sync_api import sync_playwright

def fetch_x_mentions(keyword: str, limit: int = 5):
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        search_url = f"https://twitter.com/search?q={keyword}&src=typed_query&f=live"
        page.goto(search_url, timeout=60000)

        page.wait_for_timeout(5000)

        tweets = page.locator("article").all()

        for tweet in tweets[:limit]:
            try:
                text = tweet.locator("div[lang]").inner_text()
                user = tweet.locator("a[href^='/']").first.inner_text()
                link = tweet.locator("a[href*='/status/']").first.get_attribute("href")

                results.append({
                    "platform": "X",
                    "user": user,
                    "text": text,
                    "url": f"https://twitter.com{link}"
                })
            except:
                continue

        browser.close()

    return results
    