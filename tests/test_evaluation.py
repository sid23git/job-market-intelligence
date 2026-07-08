from job_market_intel.evaluation import evaluate_retrieval
from job_market_intel.pipeline import enrich_job
from job_market_intel.sample_data import generate_jobs


def test_evaluation_reports_core_metrics():
    jobs = [enrich_job(row, index) for index, row in enumerate(generate_jobs(rows=300), start=1)]
    report = evaluate_retrieval(jobs)
    assert report["summary"]["questions"] == 4
    assert "hit_rate_at_5" in report["summary"]
    assert "mean_reciprocal_rank" in report["summary"]
    assert "citation_coverage" in report["summary"]

