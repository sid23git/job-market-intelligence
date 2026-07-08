from job_market_intel.nlp import extract_skills, infer_experience_level, infer_role_family, parse_salary_lpa


def test_extract_skills_detects_aliases():
    skills = extract_skills("LLM Engineer", "Build retrieval-augmented generation with pgvector")
    assert "LLM" in skills
    assert "RAG" in skills
    assert "Vector Databases" in skills


def test_infer_role_family_prefers_title_signal():
    role = infer_role_family("Cloud Data Engineer", "Build Spark pipelines and dbt models")
    assert role == "Data Engineer"


def test_parse_salary_lpa_range():
    assert parse_salary_lpa("Compensation is 18-28 LPA") == (18.0, 28.0)


def test_infer_experience_level_entry():
    assert infer_experience_level("Data Analyst Intern", "Entry level analytics") == "Entry"

