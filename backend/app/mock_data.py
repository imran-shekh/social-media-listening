def get_mock_mentions(keyword: str):
    return [
        {
            "user": "tech_guru",
            "text": f"Really impressed with {keyword}!",
            "platform": "X"
        },
        {
            "user": "startup_news",
            "text": f"{keyword} is trending in startups 🚀",
            "platform": "LinkedIn"
        }
    ]
