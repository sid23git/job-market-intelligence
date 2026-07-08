from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from job_market_intel.evaluation import write_evaluation_report
from job_market_intel.pipeline import load_jobs_csv, write_enriched_csv
from job_market_intel.sample_data import write_jobs_csv


def run_pipeline(rows: int, evaluate: bool) -> None:
    generated_path = ROOT / "data" / "generated_jobs.csv"
    enriched_path = ROOT / "data" / "enriched_jobs.csv"
    evaluation_path = ROOT / "data" / "evaluation_report.json"

    write_jobs_csv(generated_path, rows=rows)
    jobs = load_jobs_csv(generated_path)
    write_enriched_csv(jobs, enriched_path)
    print(f"Wrote {len(jobs):,} enriched jobs to {enriched_path}")

    if evaluate:
        write_evaluation_report(jobs, evaluation_path)
        print(f"Wrote evaluation report to {evaluation_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate, enrich, and evaluate job-market data.")
    parser.add_argument("--rows", type=int, default=10000)
    parser.add_argument("--evaluate", action="store_true")
    args = parser.parse_args()

    try:
        from prefect import flow

        flow(name="job-market-intelligence-pipeline")(run_pipeline)(args.rows, args.evaluate)
    except Exception:
        run_pipeline(args.rows, args.evaluate)


if __name__ == "__main__":
    main()

