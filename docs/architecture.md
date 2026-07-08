# Architecture

The platform is intentionally built like a small production system rather than a notebook demo.

```mermaid
flowchart TD
    A["Raw job postings"] --> B["Generation / CSV ingestion"]
    B --> C["Cleaning and normalization"]
    C --> D["NLP enrichment"]
    D --> E["Role family"]
    D --> F["Skills"]
    D --> G["Salary band"]
    D --> H["PostgreSQL"]
    D --> I["Retrieval index"]
    I --> J["Grounded analyst answers"]
    H --> K["FastAPI"]
    J --> K
    K --> L["Streamlit UI"]
    K --> M["Evaluation endpoint"]
```

## Data Flow

1. `scripts/run_pipeline.py` generates or ingests job postings.
2. `pipeline.py` cleans rows and enriches them with skills, role family, seniority, and salary.
3. `database.py` stores enriched rows in PostgreSQL when `USE_DATABASE=true`.
4. `retrieval.py` builds a local TF-IDF retrieval index and returns cited evidence.
5. `api.py` exposes analytics, job search, analyst answers, and evaluation.
6. `streamlit_app.py` provides the dashboard.

## Production Extensions

- Replace synthetic data with approved job board exports or company ATS data.
- Add scheduled Prefect deployments.
- Store embeddings in pgvector and use SQL vector search.
- Add auth, rate limits, and audit logging.
- Add model-based reranking and answer generation behind a strict citation policy.

