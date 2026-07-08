from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from job_market_intel.analytics import filter_jobs, skill_gap_for_role, top_skills
from job_market_intel.models import JobPosting, SearchResult
from job_market_intel.taxonomy import LOCATIONS, ROLE_FAMILIES


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]+", text.lower()))


@dataclass
class AnalystAnswer:
    answer: str
    confidence: float
    citations: list[dict[str, object]]
    metrics: dict[str, object]

    def to_dict(self) -> dict[str, object]:
        return {
            "answer": self.answer,
            "confidence": self.confidence,
            "citations": self.citations,
            "metrics": self.metrics,
        }


class JobRetriever:
    def __init__(self, jobs: list[JobPosting]):
        self.jobs = jobs
        self.documents = [job.document_text for job in jobs]
        self._vectorizer = None
        self._matrix = None
        self._fit_vectorizer()

    def _fit_vectorizer(self) -> None:
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer

            self._vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=1)
            self._matrix = self._vectorizer.fit_transform(self.documents)
        except Exception:
            self._vectorizer = None
            self._matrix = None

    def search(
        self,
        query: str,
        *,
        k: int = 5,
        location: str | None = None,
        role_family: str | None = None,
    ) -> list[SearchResult]:
        candidate_indexes = [
            index
            for index, job in enumerate(self.jobs)
            if (not location or job.location.lower() == location.lower())
            and (not role_family or job.role_family.lower() == role_family.lower())
        ]
        if not candidate_indexes:
            return []
        if self._vectorizer is not None and self._matrix is not None:
            return self._sklearn_search(query, candidate_indexes, k)
        return self._fallback_search(query, candidate_indexes, k)

    def _sklearn_search(self, query: str, candidate_indexes: list[int], k: int) -> list[SearchResult]:
        from sklearn.metrics.pairwise import cosine_similarity

        query_vector = self._vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self._matrix[candidate_indexes]).flatten()
        ranked = sorted(zip(candidate_indexes, similarities), key=lambda item: item[1], reverse=True)
        return [
            SearchResult(
                job=self.jobs[index],
                score=float(score),
                rationale=f"TF-IDF semantic overlap score {score:.3f}",
            )
            for index, score in ranked[:k]
        ]

    def _fallback_search(self, query: str, candidate_indexes: list[int], k: int) -> list[SearchResult]:
        query_tokens = _tokens(query)
        scored: list[tuple[int, float]] = []
        for index in candidate_indexes:
            doc_tokens = _tokens(self.documents[index])
            overlap = len(query_tokens & doc_tokens)
            denominator = math.sqrt(max(len(query_tokens), 1) * max(len(doc_tokens), 1))
            scored.append((index, overlap / denominator))
        ranked = sorted(scored, key=lambda item: item[1], reverse=True)
        return [
            SearchResult(
                job=self.jobs[index],
                score=score,
                rationale=f"Token overlap score {score:.3f}",
            )
            for index, score in ranked[:k]
        ]


def detect_location(query: str) -> str | None:
    lowered = query.lower()
    for location in LOCATIONS:
        if location.lower() in lowered:
            return location
    return None


def detect_role(query: str) -> str | None:
    lowered = query.lower()
    for role, keywords in ROLE_FAMILIES.items():
        if role.lower() in lowered or any(keyword in lowered for keyword in keywords):
            return role
    return None


def answer_question(jobs: list[JobPosting], query: str, k: int = 5) -> AnalystAnswer:
    location = detect_location(query)
    role = detect_role(query)
    retriever = JobRetriever(jobs)
    results = retriever.search(query, k=k, location=location, role_family=role)
    scoped_jobs = filter_jobs(jobs, location=location, role_family=role)
    if not scoped_jobs:
        scoped_jobs = jobs

    cited_jobs = [result.job for result in results]
    citation_payload = [result.to_dict() for result in results]
    skill_source = cited_jobs if cited_jobs else scoped_jobs
    top_skill_names = [item["skill"] for item in top_skills(skill_source, limit=8)]
    top_roles = Counter(job.role_family for job in scoped_jobs).most_common(3)
    top_locations = Counter(job.location for job in scoped_jobs).most_common(3)
    avg_salary = round(sum(job.salary_midpoint_lpa for job in scoped_jobs) / len(scoped_jobs), 2)
    confidence = round(sum(result.score for result in results) / max(len(results), 1), 3)

    if role and ("learn" in query.lower() or "fresher" in query.lower()):
        recommended = skill_gap_for_role(jobs, role, limit=8)
        answer = (
            f"For {role} roles, prioritize {', '.join(recommended[:5])}. "
            f"Then add portfolio evidence around {', '.join(recommended[5:8])}. "
            f"This is based on {len(filter_jobs(jobs, role_family=role))} matching postings."
        )
    elif "location" in query.lower() or "city" in query.lower() or "where" in query.lower():
        answer = (
            "The strongest locations in this corpus are "
            f"{', '.join(f'{name} ({count})' for name, count in top_locations)}. "
            f"The leading skills in those matches are {', '.join(top_skill_names[:6])}."
        )
    else:
        scope = []
        if role:
            scope.append(role)
        if location:
            scope.append(location)
        scope_text = " for " + " in ".join(scope) if scope else ""
        answer = (
            f"Top demand signals{scope_text}: {', '.join(top_skill_names[:8])}. "
            f"The average salary midpoint is {avg_salary} LPA. "
            f"Most common role clusters include "
            f"{', '.join(f'{name} ({count})' for name, count in top_roles)}."
        )

    return AnalystAnswer(
        answer=answer,
        confidence=confidence,
        citations=citation_payload,
        metrics={
            "matched_jobs": len(scoped_jobs),
            "retrieved_citations": len(results),
            "detected_location": location,
            "detected_role": role,
        },
    )

