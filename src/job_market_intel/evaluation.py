from __future__ import annotations

import json
from pathlib import Path

from job_market_intel.models import JobPosting
from job_market_intel.retrieval import JobRetriever, answer_question

EVAL_SET = [
    {
        "question": "Which AI skills are trending in Bengaluru?",
        "expected_terms": {"LLM", "RAG", "Embeddings", "Vector Databases"},
    },
    {
        "question": "What should a fresher learn for Data Engineer roles?",
        "expected_terms": {"Python", "SQL", "Spark", "Airflow", "dbt"},
    },
    {
        "question": "Which tools matter for MLOps Engineer jobs?",
        "expected_terms": {"MLOps", "MLflow", "Docker", "Kubernetes"},
    },
    {
        "question": "What analytics skills are important for Data Analyst roles?",
        "expected_terms": {"SQL", "Power BI", "Tableau", "Statistics"},
    },
]


def evaluate_retrieval(jobs: list[JobPosting], k: int = 5) -> dict[str, object]:
    retriever = JobRetriever(jobs)
    rows: list[dict[str, object]] = []
    hits = 0
    reciprocal_ranks: list[float] = []
    citation_answers = 0

    for item in EVAL_SET:
        question = item["question"]
        expected_terms = item["expected_terms"]
        results = retriever.search(question, k=k)
        answer = answer_question(jobs, question, k=k)
        citation_answers += int(bool(answer.citations))

        first_hit_rank = 0
        for rank, result in enumerate(results, start=1):
            result_terms = set(result.job.skills) | {result.job.role_family}
            if expected_terms & result_terms:
                first_hit_rank = rank
                break

        hit = first_hit_rank > 0
        hits += int(hit)
        reciprocal_ranks.append(1 / first_hit_rank if first_hit_rank else 0)
        rows.append(
            {
                "question": question,
                "hit_at_k": hit,
                "first_hit_rank": first_hit_rank,
                "answer_confidence": answer.confidence,
                "citations": len(answer.citations),
            }
        )

    total = len(EVAL_SET)
    summary = {
        "questions": total,
        "hit_rate_at_5": round(hits / total, 3),
        "mean_reciprocal_rank": round(sum(reciprocal_ranks) / total, 3),
        "citation_coverage": round(citation_answers / total, 3),
    }
    return {"summary": summary, "rows": rows}


def write_evaluation_report(jobs: list[JobPosting], path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    report = evaluate_retrieval(jobs)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return path

