from __future__ import annotations

import os

import pandas as pd
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

st.set_page_config(page_title="Job-Market Intelligence", page_icon=":bar_chart:", layout="wide")


def api_get(path: str) -> dict:
    response = requests.get(f"{API_BASE_URL}{path}", timeout=20)
    response.raise_for_status()
    return response.json()


def api_post(path: str, payload: dict) -> dict:
    response = requests.post(f"{API_BASE_URL}{path}", json=payload, timeout=30)
    response.raise_for_status()
    return response.json()


st.title("Job-Market Intelligence")

try:
    health = api_get("/health")
    overview = api_get("/analytics/overview")
except Exception as exc:
    st.error(f"API unavailable: {exc}")
    st.stop()

metric_cols = st.columns(4)
metric_cols[0].metric("Jobs", f"{health['jobs_loaded']:,}")
metric_cols[1].metric("Avg salary", f"{overview['average_salary_lpa']} LPA")
metric_cols[2].metric("Roles", len(overview["roles"]))
metric_cols[3].metric("Locations", len(overview["locations"]))

tab_overview, tab_ask, tab_jobs, tab_eval = st.tabs(["Market", "Analyst", "Jobs", "Evaluation"])

with tab_overview:
    left, right = st.columns(2)
    with left:
        skills_df = pd.DataFrame(overview["top_skills"])
        st.subheader("Top Skills")
        st.bar_chart(skills_df, x="skill", y="count", use_container_width=True)
    with right:
        roles_df = pd.DataFrame(overview["roles"])
        st.subheader("Role Demand")
        st.bar_chart(roles_df, x="role_family", y="count", use_container_width=True)

    salary_df = pd.DataFrame(overview["salary_by_role"])
    st.subheader("Salary by Role")
    st.dataframe(salary_df, use_container_width=True, hide_index=True)

with tab_ask:
    question = st.text_input(
        "Ask the analyst",
        value="Which AI skills are trending in Bengaluru?",
        label_visibility="collapsed",
    )
    ask_cols = st.columns([1, 5])
    k = ask_cols[0].slider("Citations", min_value=3, max_value=10, value=5)
    if ask_cols[1].button("Run Analyst", type="primary", use_container_width=True):
        result = api_post("/ask", {"question": question, "k": k})
        st.write(result["answer"])
        st.caption(f"Confidence: {result['confidence']} | Matched jobs: {result['metrics']['matched_jobs']}")
        st.subheader("Citations")
        st.dataframe(pd.DataFrame(result["citations"]), use_container_width=True, hide_index=True)

with tab_jobs:
    jobs = api_get("/jobs?limit=100")
    jobs_df = pd.DataFrame(jobs["jobs"])
    st.dataframe(
        jobs_df[
            [
                "job_id",
                "title",
                "company",
                "location",
                "role_family",
                "experience_level",
                "salary_midpoint_lpa",
                "skills",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )

with tab_eval:
    report = api_get("/evaluate")
    summary = report["summary"]
    eval_cols = st.columns(3)
    eval_cols[0].metric("Hit@5", summary["hit_rate_at_5"])
    eval_cols[1].metric("MRR", summary["mean_reciprocal_rank"])
    eval_cols[2].metric("Citation coverage", summary["citation_coverage"])
    st.dataframe(pd.DataFrame(report["rows"]), use_container_width=True, hide_index=True)
