from __future__ import annotations

from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

from job_market_intel.analytics import overview, top_skills
from job_market_intel.bootstrap import load_demo_jobs
from job_market_intel.evaluation import evaluate_retrieval
from job_market_intel.retrieval import answer_question

app = FastAPI(
    title="Job-Market Intelligence API",
    description="Data/AI job analytics and grounded RAG analyst.",
    version="0.1.0",
)


class AskRequest(BaseModel):
    question: str = Field(..., min_length=5, examples=["Which AI skills are trending in Bengaluru?"])
    k: int = Field(default=5, ge=1, le=20)


@app.get("/health")
def health() -> dict[str, object]:
    jobs = load_demo_jobs()
    return {"status": "ok", "jobs_loaded": len(jobs)}


@app.get("/jobs")
def list_jobs(
    limit: int = Query(default=25, ge=1, le=250),
    location: str | None = None,
    role_family: str | None = None,
) -> dict[str, object]:
    jobs = load_demo_jobs()
    filtered = [
        job
        for job in jobs
        if (not location or job.location.lower() == location.lower())
        and (not role_family or job.role_family.lower() == role_family.lower())
    ]
    return {"count": len(filtered), "jobs": [job.to_dict() for job in filtered[:limit]]}


@app.get("/analytics/overview")
def analytics_overview() -> dict[str, object]:
    return overview(load_demo_jobs())


@app.get("/analytics/skills")
def analytics_skills(limit: int = Query(default=15, ge=1, le=50)) -> dict[str, object]:
    return {"skills": top_skills(load_demo_jobs(), limit=limit)}


@app.post("/ask")
def ask(request: AskRequest) -> dict[str, object]:
    return answer_question(load_demo_jobs(), request.question, k=request.k).to_dict()


@app.get("/evaluate")
def evaluate() -> dict[str, object]:
    return evaluate_retrieval(load_demo_jobs())

