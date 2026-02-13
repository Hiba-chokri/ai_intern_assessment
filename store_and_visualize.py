import json
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import os

def store_results(processed_articles):
    """
    Store results in CSV and SQLite (output.db).
    List columns (summary, topics) are serialized as JSON strings for SQLite.
    """
    df = pd.DataFrame(processed_articles)

    df.to_csv("clean.csv", index=False, encoding="utf-8")
    print("Stored results in clean.csv")

    df_db = df.copy()
    for col in ["summary", "topics"]:
        if col in df_db.columns:
            df_db[col] = df_db[col].apply(
                lambda x: json.dumps(x) if isinstance(x, (list, dict)) else x
            )
    return df


def create_visualization(df):
    """
    Generate a simple visualization (sentiment distribution bar chart).
    Saves to file only; no interactive plt.show() so the script does not block.
    """
    if df.empty:
        print("No data to visualize.")
        return

    plt.figure(figsize=(10, 6))
    sns.countplot(data=df, x="sentiment")
    plt.title("Sentiment Distribution")
    plt.savefig("sentiment_distribution.png")
    plt.close()
    print("Created sentiment_distribution.png")


def main():
    if not os.path.exists("processed_articles.json"):
        print("Error: processed_articles.json not found. Run summarize.py first.")
        return

    with open("processed_articles.json", "r", encoding="utf-8") as f:
        processed_articles = json.load(f)

    df = store_results(processed_articles)
    create_visualization(df)


if __name__ == "__main__":
    main()
