from __future__ import annotations

from collections import Counter, defaultdict

from job_market_intel.models import JobPosting


def filter_jobs(
    jobs: list[JobPosting],
    *,
    location: str | None = None,
    role_family: str | None = None,
    skill: str | None = None,
) -> list[JobPosting]:
    filtered = jobs
    if location:
        filtered = [job for job in filtered if job.location.lower() == location.lower()]
    if role_family:
        filtered = [job for job in filtered if job.role_family.lower() == role_family.lower()]
    if skill:
        filtered = [job for job in filtered if skill.lower() in {item.lower() for item in job.skills}]
    return filtered


def top_skills(jobs: list[JobPosting], limit: int = 15) -> list[dict[str, object]]:
    counts: Counter[str] = Counter()
    for job in jobs:
        counts.update(job.skills)
    return [{"skill": skill, "count": count} for skill, count in counts.most_common(limit)]


def role_distribution(jobs: list[JobPosting]) -> list[dict[str, object]]:
    counts = Counter(job.role_family for job in jobs)
    return [{"role_family": role, "count": count} for role, count in counts.most_common()]


def location_distribution(jobs: list[JobPosting]) -> list[dict[str, object]]:
    counts = Counter(job.location for job in jobs)
    return [{"location": location, "count": count} for location, count in counts.most_common()]


def salary_by_role(jobs: list[JobPosting]) -> list[dict[str, object]]:
    salaries: dict[str, list[float]] = defaultdict(list)
    for job in jobs:
        salaries[job.role_family].append(job.salary_midpoint_lpa)
    return [
        {
            "role_family": role,
            "avg_salary_lpa": round(sum(values) / len(values), 2),
            "samples": len(values),
        }
        for role, values in sorted(salaries.items())
    ]


def overview(jobs: list[JobPosting]) -> dict[str, object]:
    average_salary = 0.0
    if jobs:
        average_salary = round(sum(job.salary_midpoint_lpa for job in jobs) / len(jobs), 2)
    return {
        "total_jobs": len(jobs),
        "average_salary_lpa": average_salary,
        "top_skills": top_skills(jobs, limit=10),
        "roles": role_distribution(jobs),
        "locations": location_distribution(jobs),
        "salary_by_role": salary_by_role(jobs),
    }


def skill_gap_for_role(jobs: list[JobPosting], role_family: str, limit: int = 8) -> list[str]:
    role_jobs = filter_jobs(jobs, role_family=role_family)
    return [item["skill"] for item in top_skills(role_jobs, limit=limit)]

