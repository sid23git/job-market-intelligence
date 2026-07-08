# Job-Market Intelligence Platform + RAG Analyst

A portfolio-grade Data/AI engineering project for 2026 hiring. It ingests job postings, extracts role and skill signals, builds analytics, and serves a grounded RAG-style analyst over the job corpus.

## Why This Project Stands Out

This is not a notebook-only ML demo. It shows the skills hiring teams expect from Data/AI engineers:

- Data ingestion and cleaning pipeline
- NLP-based skill and role extraction
- Retrieval-augmented question answering with citations
- FastAPI service layer
- Streamlit analytics UI
- PostgreSQL + pgvector-ready Docker setup
- Automated tests and CI
- Evaluation metrics for retrieval quality

## Architecture

```mermaid
flowchart LR
    A["Synthetic / CSV job postings"] --> B["Pipeline: clean + enrich"]
    B --> C["Skill and role extraction"]
    C --> D["PostgreSQL"]
    C --> E["Local retrieval index"]
    E --> F["RAG analyst"]
    D --> G["FastAPI"]
    F --> G
    G --> H["Streamlit dashboard"]
    G --> I["Evaluation report"]
```

## Quick Start

### Local Python

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
python scripts/run_pipeline.py --rows 10000
uvicorn job_market_intel.api:app --reload
```

In another terminal:

```bash
streamlit run app/streamlit_app.py
```

Open:

- API docs: `http://localhost:8000/docs`
- Dashboard: `http://localhost:8501`

### Screenshot

![Dashboard analyst smoke test](docs/dashboard-smoke.png)

### Docker

```bash
docker compose up --build
```

Services:

- API: `http://localhost:8000`
- Streamlit: `http://localhost:8501`
- PostgreSQL: `localhost:5432`

## Example Questions

- Which AI skills are trending in Bengaluru?
- What should a fresher learn for Data Engineer roles?
- Which cities have the most MLOps demand?
- What are the top skills for LLM Engineer jobs?

## Evaluation Snapshot

Run:

```bash
python scripts/run_pipeline.py --rows 10000 --evaluate
```

The command writes:

- `data/generated_jobs.csv`
- `data/enriched_jobs.csv`
- `data/evaluation_report.json`

The evaluation reports hit rate, MRR, and citation coverage across representative analyst questions.

## Resume Bullets

- Built a job-market intelligence platform processing 10k+ job postings, extracting role and skill trends with NLP, and serving grounded RAG-style career insights through FastAPI and Streamlit.
- Designed an end-to-end data pipeline with reproducible Docker deployment, PostgreSQL storage, retrieval evaluation, API documentation, and CI-backed tests.
- Implemented retrieval quality checks including hit rate, MRR, confidence scoring, and citation coverage to reduce ungrounded AI responses.

## Tech Stack

`Python`, `FastAPI`, `Streamlit`, `PostgreSQL`, `pgvector`, `Pandas`, `scikit-learn`, `Prefect`, `Docker`, `GitHub Actions`

## Repository Map

- `src/job_market_intel/` - core package, API, NLP, pipeline, retrieval, evaluation
- `app/streamlit_app.py` - dashboard and analyst UI
- `scripts/run_pipeline.py` - reproducible ingestion and evaluation job
- `tests/` - unit tests for NLP, analytics, and retrieval
- `docs/` - architecture, demo script, resume positioning
- `infra/init.sql` - PostgreSQL and pgvector bootstrap
