from __future__ import annotations

from typing import Iterable

from job_market_intel.models import JobPosting


def _load_sqlalchemy():
    from sqlalchemy import Float, String, Text, create_engine, text
    from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

    return create_engine, text, DeclarativeBase, Mapped, Session, mapped_column, Float, String, Text


create_engine, text, DeclarativeBase, Mapped, Session, mapped_column, Float, String, Text = (
    _load_sqlalchemy()
)


class Base(DeclarativeBase):
    pass


class JobPostingRow(Base):
    __tablename__ = "job_postings"

    job_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    title: Mapped[str] = mapped_column(String(200), index=True)
    company: Mapped[str] = mapped_column(String(120))
    location: Mapped[str] = mapped_column(String(80), index=True)
    experience_level: Mapped[str] = mapped_column(String(40), index=True)
    min_salary_lpa: Mapped[float] = mapped_column(Float)
    max_salary_lpa: Mapped[float] = mapped_column(Float)
    description: Mapped[str] = mapped_column(Text)
    posted_date: Mapped[str] = mapped_column(String(20), index=True)
    source_url: Mapped[str] = mapped_column(Text)
    role_family: Mapped[str] = mapped_column(String(80), index=True)
    skills_csv: Mapped[str] = mapped_column(Text)
    document_text: Mapped[str] = mapped_column(Text)

    @classmethod
    def from_job(cls, job: JobPosting) -> "JobPostingRow":
        return cls(
            job_id=job.job_id,
            title=job.title,
            company=job.company,
            location=job.location,
            experience_level=job.experience_level,
            min_salary_lpa=job.min_salary_lpa,
            max_salary_lpa=job.max_salary_lpa,
            description=job.description,
            posted_date=job.posted_date,
            source_url=job.source_url,
            role_family=job.role_family,
            skills_csv=", ".join(job.skills),
            document_text=job.document_text,
        )

    def to_job(self) -> JobPosting:
        return JobPosting(
            job_id=self.job_id,
            title=self.title,
            company=self.company,
            location=self.location,
            experience_level=self.experience_level,
            min_salary_lpa=self.min_salary_lpa,
            max_salary_lpa=self.max_salary_lpa,
            description=self.description,
            posted_date=self.posted_date,
            source_url=self.source_url,
            role_family=self.role_family,
            skills=tuple(skill.strip() for skill in self.skills_csv.split(",") if skill.strip()),
        )


def make_engine(database_url: str):
    return create_engine(database_url, pool_pre_ping=True)


def init_database(engine) -> None:
    with engine.begin() as connection:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(engine)


def save_jobs(engine, jobs: Iterable[JobPosting]) -> int:
    job_list = list(jobs)
    with Session(engine) as session:
        session.query(JobPostingRow).delete()
        session.add_all(JobPostingRow.from_job(job) for job in job_list)
        session.commit()
    return len(job_list)


def load_jobs(engine, limit: int | None = None) -> list[JobPosting]:
    with Session(engine) as session:
        query = session.query(JobPostingRow).order_by(JobPostingRow.posted_date.desc())
        if limit is not None:
            query = query.limit(limit)
        return [row.to_job() for row in query.all()]

