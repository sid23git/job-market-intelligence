from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

from job_market_intel.taxonomy import LOCATIONS

ROLE_BLUEPRINTS: dict[str, dict[str, object]] = {
    "Data Engineer": {
        "titles": ["Data Engineer", "Cloud Data Engineer", "ETL Data Engineer"],
        "skills": ["Python", "SQL", "Spark", "Airflow", "dbt", "PostgreSQL", "AWS", "Docker"],
    },
    "AI Engineer": {
        "titles": ["AI Engineer", "Generative AI Engineer", "LLM Engineer"],
        "skills": ["Python", "LLM", "RAG", "LangChain", "Embeddings", "Vector Databases", "FastAPI"],
    },
    "Machine Learning Engineer": {
        "titles": ["Machine Learning Engineer", "Applied ML Engineer", "NLP Engineer"],
        "skills": ["Python", "scikit-learn", "PyTorch", "Machine Learning", "NLP", "MLflow", "Docker"],
    },
    "MLOps Engineer": {
        "titles": ["MLOps Engineer", "ML Platform Engineer", "Model Serving Engineer"],
        "skills": ["Python", "MLOps", "MLflow", "Kubernetes", "Docker", "Prometheus", "Grafana"],
    },
    "Analytics Engineer": {
        "titles": ["Analytics Engineer", "BI Analytics Engineer", "Data Modeling Engineer"],
        "skills": ["SQL", "dbt", "Snowflake", "BigQuery", "Tableau", "Power BI", "Statistics"],
    },
    "Data Analyst": {
        "titles": ["Data Analyst", "Product Data Analyst", "Business Data Analyst"],
        "skills": ["SQL", "Python", "Excel", "Power BI", "Tableau", "A/B Testing", "Statistics"],
    },
}

COMPANIES = [
    "FinSight Labs",
    "CloudKart",
    "NexaPay",
    "HealthGrid",
    "RetailIQ",
    "EduVerse",
    "LogiStack",
    "InsureAI",
    "TalentMesh",
    "DataFoundry",
]

DOMAINS = [
    "fintech",
    "healthcare",
    "retail analytics",
    "supply chain",
    "edtech",
    "insurance",
    "developer productivity",
]


def _posted_date(rng: random.Random) -> str:
    start = date(2025, 8, 1)
    return (start + timedelta(days=rng.randint(0, 290))).isoformat()


def _salary_for(role: str, level: str, rng: random.Random) -> tuple[float, float]:
    base = {
        "Data Analyst": 6,
        "Analytics Engineer": 9,
        "Data Engineer": 10,
        "Machine Learning Engineer": 12,
        "AI Engineer": 13,
        "MLOps Engineer": 14,
    }.get(role, 9)
    level_bonus = {"Entry": 0, "Mid": 5, "Senior": 13}.get(level, 5)
    low = base + level_bonus + rng.randint(0, 4)
    high = low + rng.randint(5, 12)
    return float(low), float(high)


def generate_jobs(rows: int = 10000, seed: int = 42) -> list[dict[str, str]]:
    rng = random.Random(seed)
    generated: list[dict[str, str]] = []
    levels = ["Entry", "Mid", "Senior"]
    for index in range(1, rows + 1):
        role = rng.choice(list(ROLE_BLUEPRINTS))
        blueprint = ROLE_BLUEPRINTS[role]
        title = rng.choice(blueprint["titles"])  # type: ignore[arg-type]
        company = rng.choice(COMPANIES)
        location = rng.choice(LOCATIONS)
        level = rng.choices(levels, weights=[25, 55, 20], k=1)[0]
        skills = rng.sample(blueprint["skills"], k=min(len(blueprint["skills"]), rng.randint(4, 7)))  # type: ignore[arg-type]
        min_salary, max_salary = _salary_for(role, level, rng)
        domain = rng.choice(DOMAINS)
        description = (
            f"{company} is hiring a {level.lower()} {title} for {domain}. "
            f"You will build production data and AI systems using {', '.join(skills)}. "
            f"The role includes stakeholder communication, clean documentation, testing, "
            f"and deployment ownership. Compensation is {min_salary:g}-{max_salary:g} LPA."
        )
        generated.append(
            {
                "job_id": f"JOB-{index:06d}",
                "title": title,
                "company": company,
                "location": location,
                "description": description,
                "posted_date": _posted_date(rng),
                "source_url": f"https://example.jobs/{index:06d}",
            }
        )
    return generated


def write_jobs_csv(path: str | Path, rows: int = 10000, seed: int = 42) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    jobs = generate_jobs(rows=rows, seed=seed)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(jobs[0]))
        writer.writeheader()
        writer.writerows(jobs)
    return path

