from job_market_intel.retrieval import answer_question
from job_market_intel.sample_data import generate_jobs
from job_market_intel.pipeline import enrich_job


def _jobs(rows=300):
    return [enrich_job(row, index) for index, row in enumerate(generate_jobs(rows=rows), start=1)]


def test_answer_question_returns_citations():
    result = answer_question(_jobs(), "Which AI skills are trending in Bengaluru?", k=5)
    assert result.answer
    assert result.citations
    assert result.metrics["retrieved_citations"] > 0


def test_answer_question_detects_role_for_learning_path():
    result = answer_question(_jobs(), "What should a fresher learn for Data Engineer roles?", k=5)
    assert "Data Engineer" in result.answer
    assert "Python" in result.answer or "SQL" in result.answer

