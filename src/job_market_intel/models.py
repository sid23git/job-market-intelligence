from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class JobPosting:
    job_id: str
    title: str
    company: str
    location: str
    experience_level: str
    min_salary_lpa: float
    max_salary_lpa: float
    description: str
    posted_date: str
    source_url: str
    role_family: str
    skills: tuple[str, ...]

    @property
    def salary_midpoint_lpa(self) -> float:
        return round((self.min_salary_lpa + self.max_salary_lpa) / 2, 2)

    @property
    def document_text(self) -> str:
        skills = ", ".join(self.skills)
        return (
            f"{self.title} at {self.company} in {self.location}. "
            f"Role family: {self.role_family}. Experience: {self.experience_level}. "
            f"Salary: {self.min_salary_lpa}-{self.max_salary_lpa} LPA. "
            f"Skills: {skills}. Description: {self.description}"
        )

    def to_dict(self) -> dict[str, object]:
        data = asdict(self)
        data["skills"] = list(self.skills)
        data["salary_midpoint_lpa"] = self.salary_midpoint_lpa
        return data


@dataclass(frozen=True)
class SearchResult:
    job: JobPosting
    score: float
    rationale: str

    def to_dict(self) -> dict[str, object]:
        return {
            "job_id": self.job.job_id,
            "title": self.job.title,
            "company": self.job.company,
            "location": self.job.location,
            "role_family": self.job.role_family,
            "skills": list(self.job.skills),
            "score": round(self.score, 4),
            "rationale": self.rationale,
            "source_url": self.job.source_url,
        }

