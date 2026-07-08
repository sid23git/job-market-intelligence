from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from job_market_intel.pipeline import load_jobs_csv
from job_market_intel.sample_data import write_jobs_csv
from job_market_intel.settings import get_settings


@lru_cache(maxsize=1)
def load_demo_jobs():
    settings = get_settings()
    generated_path = Path("data/generated_jobs.csv")
    if not generated_path.exists():
        write_jobs_csv(generated_path, rows=settings.demo_data_size)
    jobs = load_jobs_csv(generated_path, limit=settings.demo_data_size)

    if settings.use_database:
        try:
            from job_market_intel.database import init_database, load_jobs, make_engine, save_jobs

            engine = make_engine(settings.database_url)
            init_database(engine)
            stored_jobs = load_jobs(engine, limit=settings.demo_data_size)
            if stored_jobs:
                return stored_jobs
            save_jobs(engine, jobs)
        except Exception:
            return jobs
    return jobs

