# Financial News Processing Pipeline

An automated data ingestion and processing pipeline that fetches financial news articles, performs RAG-style summarization and classification, then stores structured results and generates sentiment visualizations. This project demonstrates a complete end-to-end workflow similar to n8n automation, implemented in pure Python.

## Table of Contents
- [Project Goal](#project-goal)
- [Architecture Overview](#architecture-overview)
- [Setup Instructions](#setup-instructions)
- [Pipeline Components](#pipeline-components)
- [Implementation Details](#implementation-details)
- [Part 4: Pipeline Design & Scaling](#part-4-pipeline-design--scaling)

---

## Project Goal

Create an automated pipeline workflow (similar to n8n) using Python that:
1. Fetches real-time financial news data from external APIs
2. Processes and enriches the data using RAG-style techniques with a simulated LLM
3. Stores structured outputs in multiple formats (JSON, CSV)
4. Generates data visualizations for sentiment analysis

This serves as a foundation for building production-grade data pipelines with LLM integration and demonstrates key concepts in modern data engineering and AI workflows.

---

## Architecture Overview

```
┌─────────────────┐      ┌──────────────────┐      ┌─────────────────────┐
│  Data Ingestion │ ───> │ RAG Processing   │ ───> │ Storage & Viz       │
│  (ingest.py)    │      │ (summarize.py)   │      │ (store_visualize.py)│
└─────────────────┘      └──────────────────┘      └─────────────────────┘
        │                         │                          │
        ↓                         ↓                          ↓
  raw_articles.json      processed_articles.json      clean.csv
                                                     
                                                     sentiment_distribution.png
```

---

## Setup Instructions

**Prerequisites:** Python 3.9+, pip.

1. **Clone and enter the project:**
   ```bash
   git clone <repo-url>
   cd ai_intern-assessment
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure the API key (required for ingestion):**
   - Copy `.env.example` to `.env`.
   - Set your The News API token:
     - `NEWS_API_KEY=your_token`  
     - or `openkey=your_token`  
     Get a token at [thenewsapi.com](https://www.thenewsapi.com/).

4. **Run the pipeline in order:**
   ```bash
   python ingest.py
   python summarize.py
   python store_and_visualize.py
   ```

5. **Expected outputs:**
   - `raw_articles.json` — normalized articles from the API
   - `processed_articles.json` — articles with summary, topics, sentiment
   - `clean.csv` — tabular export for analysis
   - `sentiment_distribution.png` — bar chart of sentiment counts

---

## Pipeline Components

### 1. Data Ingestion (`ingest.py`)

**Purpose:** Fetch financial news articles from an external API and normalize them into a consistent format.

**Technical Implementation:**
- **HTTP Communication:** Uses the `requests` library to establish TCP connections and send HTTPS GET requests to The News API server
- **Query Parameters:** Defines search criteria (`"stock market OR equities OR finance OR economy"`) to filter relevant financial content
- **Response Handling:** Server processes the request and returns an HTTPS response containing JSON-formatted news data
- **Pagination:** Implements page-based iteration to fetch multiple batches of articles (5 per request) until reaching the target count (10+ articles)

**Reliability Features:**
- **Retry Logic:** Exponential backoff strategy (1s, 2s, 4s) with up to 3 attempts on failure or 5xx server errors
- **Deduplication:** Maintains a `seen_urls` set to prevent duplicate articles from being stored
- **Status Validation:** Checks HTTP response codes and validates JSON structure before processing
- **Timeout Handling:** 15-second timeout per request to prevent hanging connections

**Output:**
- `raw_articles.json` — Array of normalized articles with fields:
  - `source`: Publication name
  - `title`: Article headline
  - `url`: Unique article URL (deduplicated)
  - `published_at`: Timestamp
  - `raw_text`: Full article content or description

---

### 2. RAG-Style Processing (`summarize.py`)

**Purpose:** Simulate Retrieval-Augmented Generation (RAG) to summarize and classify articles using a mock LLM.

#### What is RAG?

**RAG (Retrieval-Augmented Generation)** is a technique that combines information retrieval with language model generation:
1. **Retrieve** relevant information from external sources
2. **Augment** the LLM prompt with this context
3. **Generate** responses grounded in the retrieved data

#### Why RAG Exists

Large Language Models (LLMs) have inherent limitations:
- **Limited Context Window:** Can only process a fixed amount of text at once (e.g., 4k-128k tokens)
- **No Access to Private/Recent Data:** Training data has a cutoff date and doesn't include proprietary information
- **Hallucination Risk:** May generate plausible-sounding but incorrect information

**Solution:** Instead of retraining the model (expensive, time-consuming), RAG feeds external knowledge at runtime, providing the model with relevant context to generate accurate, grounded responses.

#### How We Simulate RAG

Our simplified RAG implementation:
1. **Retrieve:** Load articles from `raw_articles.json` (external data)
2. **Chunk:** Split long articles into 500-word chunks to fit context windows
3. **Process:** Pass each chunk to the mock LLM
4. **Generate:** Extract structured outputs (summary, topics, sentiment)
5. **Store:** Save enriched data to `processed_articles.json`

**Mock LLM Implementation:**
- **Summarization:** Generates 3 bullet points by extracting text segments from the article
- **Sentiment Classification:** Rule-based keyword matching:
  - **Positive:** "growth", "profit", "record", "increase", "gain", "rise", "surge"
  - **Negative:** "loss", "decline", "crisis", "drop", "fall", "crash", "recession"
  - **Neutral:** Default when no strong indicators present
- **Topic Extraction:** Assigns from predefined categories: Finance, Markets, Economy, Equities, Business

*Note: This is a stub for reproducibility and demonstration. In production, this would use OpenAI GPT-4, Anthropic Claude, or similar LLMs with proper API integration.*

**Output:**
- `processed_articles.json` — Articles enriched with:
  - Original fields (source, title, url, published_at, raw_text)
  - `summary`: List of 3 bullet points
  - `topics`: List of relevant categories
  - `sentiment`: "positive", "negative", or "neutral"

---

### 3. Storage & Visualization (`store_and_visualize.py`)

**Purpose:** Persist processed data in CSV format and generate analytical visualizations.

**Storage Formats:**
1. **CSV Export** (`clean.csv`)
   - Tabular format for spreadsheet analysis
   - UTF-8 encoding for international character support
   - List fields (summary, topics) preserved as strings

**Visualization:**
- **Sentiment Distribution Chart** (`sentiment_distribution.png`)
  - Horizontal bar chart using matplotlib and seaborn
  - Shows count distribution across positive/negative/neutral sentiments
  - Saved as PNG file (non-blocking, suitable for automation)

---

## Implementation Details

### Current Architecture Choices

- **API Selection:** [The News API](https://www.thenewsapi.com/) (`api.thenewsapi.com`)
  - Finance/equities-focused search queries
  - Pagination support for large datasets
  - Response validation with retry logic on failures
  - URL-based deduplication to ensure data quality

- **LLM Strategy:** **Mock/Stub Implementation** (no API key required)
  - Returns rule-based summaries derived from article text
  - Sentiment determined via keyword matching
  - Topics selected from a predefined set
  - *Documented choice for reproducibility and cost efficiency during development*
  - *Production replacement: OpenAI GPT-4, Anthropic Claude, or similar with proper API integration*

- **Data Flow:** Sequential execution model
  - Step 1: `python ingest.py` → `raw_articles.json`
  - Step 2: `python summarize.py` → `processed_articles.json`
  - Step 3: `python store_and_visualize.py` → CSV, PNG outputs
  - Each step validates previous step's output before proceeding

---

## Part 4: Pipeline Design & Scaling

### 1. How would this pipeline look in n8n?

| Step | Node type | Role |
|------|-----------|------|
| 1 | **Cron Trigger** | Run on a schedule (e.g. daily). |
| 2 | **HTTP Request** | GET the news API (same URL/params as `ingest.py`). |
| 3 | **Code / Function** | Normalize the response into the five fields and deduplicate by URL. |
| 4 | **Split Out** | One item per article for parallel or sequential processing. |
| 5 | **LLM** (e.g. OpenAI) | For each article: prompt for 3 bullet points, topic(s), and sentiment; parse into `summary`, `topics`, `sentiment`. |
| 6 | **Merge** | Combine processed articles into a single array. |
| 7 | **Write to file / Database** | Save to CSV, SQLite, or a cloud DB node. |
| (optional) | **Slack / Email** | Notify on success or failure. |

Flow: **Trigger → HTTP Request → Code (normalize + dedup) → Split Out → LLM (per article) → Merge → Storage → (optional) Alerts.**

### 2. Where would you add retries, deduplication, and monitoring?

- **Retries:** On the **HTTP Request** node (ingestion) and on the **LLM** node. Use n8n’s retry-on-failure with exponential backoff (e.g. 1s, 2s, 4s) and a max attempt count.
- **Deduplication:** In the **Code/Function** node after the HTTP Request: maintain a set of seen URLs and filter out articles whose URL is already in the set before passing to Split Out. Alternatively, use a DB **upsert** keyed by URL so repeated runs do not create duplicate rows.
- **Monitoring:** In a **Code** node after the LLM step (or a dedicated “metrics” node), log success/failure counts and total execution time. Optionally send these to a metrics/alerting service or an **error handler** branch (e.g. “On failure → Slack”).

### 3. How would you turn this into a RAG system with embeddings?

Chunk the articles (reuse or extend the chunking in `summarize.py`). Generate **embeddings** for each chunk with an embedding model (e.g. OpenAI `text-embedding-3-small` or an open-source equivalent). Store the embeddings and metadata (source, url, chunk index) in a **vector database** (e.g. Pinecone, Weaviate, pgvector). At query time: embed the user query with the same model, run a **similarity search** (top-k) over the vector store, retrieve the best-matching chunks, and **inject them into the LLM prompt** as context so the model answers grounded in those chunks. Add **caching** for repeated queries, **retries** for embedding and LLM calls, and **access control** for the RAG API.

---
