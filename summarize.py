import json
import os

CHUNK_MAX_WORDS = 500

# Mock LLM: no API key required. Documented in README; in production would use OpenAI/Anthropic.
POSITIVE_KEYWORDS = ["growth", "profit", "record", "increase", "gain", "rise", "surge"]
NEGATIVE_KEYWORDS = ["loss", "decline", "crisis", "drop", "fall", "crash", "recession"]
TOPIC_OPTIONS = ["Finance", "Markets", "Economy", "Equities", "Business"]


def chunk_text(text, max_words=CHUNK_MAX_WORDS):
    """Split text into chunks of at most max_words (whitespace-split)."""
    if not (text and text.strip()):
        return []
    words = text.strip().split()
    chunks = []
    for i in range(0, len(words), max_words):
        chunk = " ".join(words[i : i + max_words])
        chunks.append(chunk)
    return chunks


def _mock_summarize_chunk(text):
    """Stub: returns 3 bullet lines and sentiment/topics from a single chunk."""
    text_lower = (text or "").lower()
    words = text.strip().split() if text else []

    if any(w in text_lower for w in POSITIVE_KEYWORDS):
        sentiment = "positive"
    elif any(w in text_lower for w in NEGATIVE_KEYWORDS):
        sentiment = "negative"
    else:
        sentiment = "neutral"

    topics = ["Finance", "Markets", "Economy"]

    if len(words) >= 3:
        bullet1 = words[0].capitalize() + " " + " ".join(words[1:3]) + "."
        mid = len(words) // 2
        bullet2 = " ".join(words[mid : mid + 5]) + "." if mid + 5 <= len(words) else "Key developments in the article."
        bullet3 = " ".join(words[-4:]) + "." if len(words) >= 4 else "Summary point 3."
        summary = [bullet1, bullet2, bullet3]
    else:
        summary = [
            "Summary point 1 (no sufficient text).",
            "Summary point 2.",
            "Summary point 3.",
        ]

    return summary, topics, sentiment


def summarize_article(article_text):
    """
    Send text to an LLM to summarize and classify.
    Returns: dict with summary (list of 3 strings), topics (list), sentiment.
    Uses a mock/stub for reproducibility; document in README.
    """
    if not (article_text and article_text.strip()):
        return {
            "summary": ["No content"],
            "topics": [],
            "sentiment": "neutral",
        }

    chunks = chunk_text(article_text, CHUNK_MAX_WORDS)

    if len(chunks) == 1:
        summary, topics, sentiment = _mock_summarize_chunk(chunks[0])
        return {"summary": summary[:3], "topics": topics, "sentiment": sentiment}

    # Multiple chunks: summarize each, take first 3 bullets from first chunk, merge sentiment (majority) and topics (union).
    all_summaries = []
    all_topics = set()
    sentiments = []

    for chunk in chunks:
        s, t, sent = _mock_summarize_chunk(chunk)
        all_summaries.extend(s)
        all_topics.update(t)
        sentiments.append(sent)

    summary = (all_summaries[:3]) if len(all_summaries) >= 3 else (all_summaries + ["Summary point 3."])[:3]
    topics = list(all_topics) if all_topics else ["General"]

    pos_count = sentiments.count("positive")
    neg_count = sentiments.count("negative")
    if pos_count > neg_count:
        sentiment = "positive"
    elif neg_count > pos_count:
        sentiment = "negative"
    else:
        sentiment = "neutral"

    return {"summary": summary, "topics": topics, "sentiment": sentiment}


def main():
    if not os.path.exists("raw_articles.json"):
        print("Error: raw_articles.json not found. Run ingest.py first.")
        return

    with open("raw_articles.json", "r", encoding="utf-8") as f:
        articles = json.load(f)

    processed_articles = []
    for article in articles:
        raw_text = article.get("raw_text", "")
        result = summarize_article(raw_text)

        processed_article = article.copy()
        processed_article.update(result)
        processed_articles.append(processed_article)

    with open("processed_articles.json", "w", encoding="utf-8") as f:
        json.dump(processed_articles, f, ensure_ascii=False, indent=2)

    print(f"Processed {len(processed_articles)} articles.")


if __name__ == "__main__":
    main()
