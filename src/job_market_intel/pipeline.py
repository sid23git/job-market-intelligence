from __future__ import annotations

import csv
from pathlib import Path

from job_market_intel.models import JobPosting
from job_market_intel.nlp import (
    extract_skills,
    infer_experience_level,
    infer_role_family,
    parse_salary_lpa,
)


def enrich_job(row: dict[str, str], fallback_index: int = 0) -> JobPosting:
    title = row.get("title", "").strip() or "Untitled Job"
    description = row.get("description", "").strip()
    min_salary, max_salary = parse_salary_lpa(description)
    role_family = infer_role_family(title, description)
    return JobPosting(
        job_id=row.get("job_id", "").strip() or f"JOB-{fallback_index:06d}",
        title=title,
        company=row.get("company", "").strip() or "Unknown Company",
        location=row.get("location", "").strip() or "Unknown",
        experience_level=infer_experience_level(title, description),
        min_salary_lpa=min_salary,
        max_salary_lpa=max_salary,
        description=description,
        posted_date=row.get("posted_date", "").strip(),
        source_url=row.get("source_url", "").strip(),
        role_family=role_family,
        skills=extract_skills(title, description),
    )


def load_jobs_csv(path: str | Path, limit: int | None = None) -> list[JobPosting]:
    jobs: list[JobPosting] = []
    with Path(path).open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for index, row in enumerate(reader, start=1):
            jobs.append(enrich_job(row, fallback_index=index))
            if limit is not None and len(jobs) >= limit:
                break
    return jobs


def write_enriched_csv(jobs: list[JobPosting], path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "job_id",
        "title",
        "company",
        "location",
        "experience_level",
        "role_family",
        "skills",
        "min_salary_lpa",
        "max_salary_lpa",
        "posted_date",
        "source_url",
        "description",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for job in jobs:
            writer.writerow(
                {
                    "job_id": job.job_id,
                    "title": job.title,
                    "company": job.company,
                    "location": job.location,
                    "experience_level": job.experience_level,
                    "role_family": job.role_family,
                    "skills": ", ".join(job.skills),
                    "min_salary_lpa": job.min_salary_lpa,
                    "max_salary_lpa": job.max_salary_lpa,
                    "posted_date": job.posted_date,
                    "source_url": job.source_url,
                    "description": job.description,
                }
            )
    return path

