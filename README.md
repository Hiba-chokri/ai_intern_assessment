# Financial News Processing Pipeline

An automated data ingestion and processing pipeline that fetches financial news articles, performs RAG-style summarization and classification using LLMs (Groq API), then stores structured results in SQLite database and generates sentiment visualizations. This project demonstrates a complete end-to-end workflow similar to n8n automation, implemented in pure Python with Docker support.

## Table of Contents
- [Project Goal](#project-goal)
- [Architecture Overview](#architecture-overview)
- [Setup Instructions](#setup-instructions)
  - [Local Setup](#local-setup)
  - [Docker Setup](#docker-setup)
- [Pipeline Components](#pipeline-components)
- [LLM Integration](#llm-integration)
- [Implementation Details](#implementation-details)
- [Part 4: Pipeline Design & Scaling](#part-4-pipeline-design--scaling)

---

## Project Goal

Create an automated pipeline workflow (similar to n8n) using Python that:
1. Fetches real-time financial news data from external APIs
2. Processes and enriches the data using RAG-style techniques with real LLMs (Groq API)
3. Stores structured outputs in multiple formats (JSON, SQLite database)
4. Generates data visualizations for sentiment analysis
5. Runs seamlessly in Docker containers for easy deployment

This serves as a foundation for building production-grade data pipelines with LLM integration and demonstrates key concepts in modern data engineering and AI workflows.

---

## Architecture Overview

```
┌─────────────────┐      ┌─LLM Processing   │ ───> │ Storage & Viz       │
│  (ingest.py)    │      │ (summarize.py)   │      │ (store_visualize.py)│
│                 │      │  + Groq API      │      │                     │
└─────────────────┘      └──────────────────┘      └─────────────────────┘
        │                         │                          │
        ↓                         ↓                          ↓
  raw_articles.json      processed_articles.json      output.db (SQLite) clean.csv
                                                     
                                                     sentiment_distribution.png
```

---

## Setup Instructions

### Local Setup

**Prerequisites:** Python 3.9+, pip.

1. **Clone and enter the project:**
   ```bash
   git clone <repo-url>
   cd ai_intern_assessment
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure API keys:**
   Create a `.env` file with:
   ```bash
   openkey=your_newsapi_token          # Get at thenewsapi.com
   GROQ_API_KEY=your_groq_api_key     # Get at console.groq.com
   ```

4. **Run the pipeline in order:**
   ```bash
   python3 ingest.py
   python3 summarize.py
   python3 store_and_visualize.py
   ```

5. **Expected outputs:**
   - `raw_articles.json` — normalized articles from the API
   - `processed_articles.json` — articles with LLM-generated summary, topics, sentiment
   - `output.db` — SQLite database with articles table
   - `sentiment_distribution.png` — bar chart of sentiment counts

### Docker Setup

**Prerequisites:** Docker and Docker Compose installed.

1. **Configure API keys:**
   Ensure `.env` file has both API keys (see Local Setup).

2. **Build and run with Docker Compose:**
   ```bash
   docker-compose up --build
   ```

3. **Alternative: Run with Docker directly:**
   ```bash
   # Build the image
   docker build -t ai-intern-app .
   
   # Run the full pipeline
   docker run --rm --env-file .env -v $(pwd):/app ai-intern-app \
     /bin/bash -c "python3 ingest.py && python3 summarize.py && python3 store_and_visualize.py"
   ```

4. **Interactive mode:**
   ```bash
   docker run -it --rm --env-file .env -v $(pwd):/app ai-intern-app /bin/bash
   ```

5. **Output files:**
   All LLM Processing (`summarize.py`)

**Purpose:** Use real LLMs via Groq API to summarize and classify articles with RAG-style processing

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
- **Timeout Implement RAG

Our RAG implementation:
1. **Retrieve:** Load articles from `raw_articles.json` (external data)
2. **Chunk:** Split long articles into 500-word chunks to fit context windows
3. **Process:** Pass each chunk to the LLM via Groq API
4. **Generate:** Extract structured JSON outputs (summary, topics, sentiment)
5. **Store:** Save enriched data to `processed_articles.json`

**LLM Implementation (Groq API):**
- **Model:** `llama-3.3-70b-versatile` - Fast, high-quality open-source model
- **Summarization:** LLM generates 3 concise bullet points capturing key information
- **Sentiment Classification:** AI-powered analysis returning positive, negative, or neutral
- **Topic Extraction:** LLM identifies relevant categories from: Finance, Markets, Economy, Equities, Business
- **Fallback:** If API fails or quota exceeded, falls back to rule-based mock implementation
- **Error Handling:** Automatic retry logic and graceful degradation to ensure pipeline reliability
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

**Storage Formats:**SQLite database and generate analytical visualizations.

**Storage:**
1. **SQLite Database** (`output.db`)
   - Structured relational database with `articles` table
   - JSON serialization for list fields (summary, topics)
   - Enables complex SQL queries for analysis
   - Example queries:
     ```sql
     -- Count articles by sentiment
     SELECT sentiment, COUNT(*) FROM articles GROUP BY sentiment;
     
     -- Find positive articles
     SELECT title, summary FROM articles WHERE sentiment='positive';
     
     -- Search by source
   LLM Integration

### Why Groq?

We use [Groq](https://groq.com) for LLM processing:

- **Free Tier:** Generous limits (14,400+ requests/day)
- **Fast:** Optimized inference on custom hardware
- **Reliable:** High uptime and stable API
- **Open Models:** Access to Llama 3.3 70B and other open-source models
- **OpenAI-Compatible:** Easy to switch to other providers if needed

### Alternative LLM Options

The code can be easily adapted for:
- **OpenAI:** GPT-4, GPT-3.5-turbo
- **Anthropic:** Claude 3.5 Sonnet
- **Google:** Gemini (requires separate SDK)
- **Local:** Ollama for completely free, offline processing

### Mock LLM Fallback

If the Groq API fails or quota is exceeded, the system automatically falls back to a rule-based mock:
- **Summarization:** Extracts key sentences from article text
- **Sentiment:** Keyword matching (positive/negative keywords)
- **Topics:** Default categories assignment
- **Purpose:** Ensures pipeline never fails completely

---

## Implementation Details

### Current Architecture Choices

- **API Selection:** [The News API](https://www.thenewsapi.com/) (`api.thenewsapi.com`)
  - Finance/equities-focused search queries
  - Pagination support for large datasets
  - Response validation with retry logic on failures
  - URL-based deduplication to ensure data quality

- **LLM Strategy:** **Groq API** with fallback to mock implementation
  - Model: `llama-3.3-70b-versatile` for high-quality analysis
  - Structured JSON output with temperature=0.3 for consistency
  - Error handling with automatic fallback
  - Mock implementation for development/testing without API costs

- **Storage:** **SQLite Database** for structured persistence
  - Single-file database for portability
  - SQL query support for complex analytics
  - JSON serialization for nested data structures

- **Containerization:** **Docker** for deployment
  - Multi-stage builds for optimized image size
  - Volume mounting for persistent data
  - Environment variable configuration via `.env`
  - Docker Compose for orchestration

- **Data Flow:** Sequential execution model
  - Step 1: `python3 ingest.py` → `raw_articles.json`
  - Step 2: `python3 summarize.py` → `processed_articles.json` (LLM processing)
  - Step 3: `python3 store_and_visualize.py` → SQLite DB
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
