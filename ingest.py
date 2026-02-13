import json
import time
import requests
from dotenv import load_dotenv
import os

load_dotenv()

def fetch_articles():
    """
    Fetch at least 10 articles from a public source (API or Web Scraping).
    Each article should have: source, title, url, published_at, raw_text.
    """
    api_key = os.getenv("openkey")
    if not api_key:
        print("Warning: openkey not set in .env; API may fail.")

    url = "https://api.thenewsapi.com/v1/news/all"
    target_count = 10
    limit_per_request = 5
    page = 1
    seen_urls = set()
    articles = []

    while len(articles) < target_count:
        params = {
            "api_token": api_key,
            "search": "stock market OR equities OR finance OR economy",
            "language": "en",
            "limit": limit_per_request,
            "page": page,
        }

        response = None
        for attempt in range(3):
            try:
                response = requests.get(url, params=params, timeout=15)
                if response.status_code == 200:
                    break
                if response.status_code >= 500 and attempt < 2:
                    time.sleep(2 ** attempt)
                    continue
                print(f"API error: status {response.status_code}, body: {response.text[:200]}")
                break
            except requests.exceptions.RequestException as e:
                print(f"Request failed (attempt {attempt + 1}/3): {e}")
                if attempt < 2:
                    time.sleep(2 ** attempt)

        if response is None or response.status_code != 200:
            print("Stopping after retries.")
            break

        data = response.json()
        batch = data.get("data", [])

        if not batch:
            print(f"No more articles. Got {len(articles)} total.")
            break

        for item in batch:
            raw_url = item.get("url") or ""
            if not raw_url or raw_url in seen_urls:
                continue
            seen_urls.add(raw_url)

            source = item.get("source")
            if isinstance(source, dict):
                source = source.get("name", "") or str(source)
            raw_text = (item.get("content") or item.get("description") or "").strip()

            clean = {
                "source": source or "",
                "title": item.get("title") or "",
                "url": raw_url,
                "published_at": item.get("published_at") or "",
                "raw_text": raw_text,
            }
            articles.append(clean)
            if len(articles) >= target_count:
                break

        if len(articles) >= target_count:
            break
        page += 1

    if len(articles) < target_count:
        print(f"Warning: fetched {len(articles)} articles (target was {target_count}).")

    print(f"Fetched {len(articles)} unique articles.")
    return articles


def main():
    articles = fetch_articles()

    with open("raw_articles.json", "w", encoding="utf-8") as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)

    print(f"Saved {len(articles)} articles to raw_articles.json")


if __name__ == "__main__":
    main()