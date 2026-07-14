"""Page 4 — Responsibility Fit (linked to Page 1/2 jobs: title, company, location)"""

from pathlib import Path
import sys

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data_loader import (
    corporate_bi_jobs,
    link_column_config,
    load_jobs,
    load_responsibility_fit,
    manufacturing_jobs,
    responsibility_job_rows,
    top_jobs_for_keywords,
)

st.set_page_config(page_title="Page 4 — Responsibility Fit", layout="wide")
st.title("Page 4 — What Matching Jobs Ask For")
st.caption(
    "Skill map for the **same** jobs as Pages 1–2 — not a bigger shortlist. "
    "Each responsibility shows up to 3 strongest examples (title, company, location)."
)

fit = load_responsibility_fit()
jobs = load_jobs()
page1 = manufacturing_jobs(jobs)
page2 = corporate_bi_jobs(jobs)

# Same pool as Pages 1–2 combined
if "expected_track" in jobs.columns:
    target_jobs = jobs[jobs["expected_track"].isin(["manufacturing", "corporate_bi", "both"])]
else:
    target_jobs = jobs
    st.warning("No expected_track yet — run TRANSFORM so Page 4 links only to match tracks.")

c1, c2, c3 = st.columns(3)
c1.metric("Page 1 (Manufacturing)", len(page1))
c2.metric("Page 2 (Corporate BI)", len(page2))
c3.metric("Page 1+2 pool (unique)", len(target_jobs))

st.subheader("You match well — and which jobs ask for this")
st.info(
    "Rows can repeat the same job under different responsibilities. "
    "That does **not** mean more fit jobs than Pages 1–2."
)
match_df = responsibility_job_rows(
    fit.get("match_well", []),
    target_jobs,
    evidence_key="evidence",
    evidence_col="your_evidence",
    max_examples=3,
    respect_tracks=True,
)
match_cols = [
    c
    for c in [
        "responsibility",
        "your_evidence",
        "title",
        "company",
        "location",
        "tracks",
        "url",
    ]
    if c in match_df.columns
]
st.dataframe(
    match_df[match_cols],
    use_container_width=True,
    hide_index=True,
    column_config=link_column_config() if "url" in match_cols else None,
)

st.markdown("#### Drill-down: pick a responsibility (top examples only)")
resp_labels = [i["responsibility"] for i in fit.get("match_well", [])]
picked = st.selectbox("Responsibility", resp_labels)
picked_item = next(i for i in fit["match_well"] if i["responsibility"] == picked)
picked_hits = top_jobs_for_keywords(
    target_jobs,
    picked_item.get("keywords", []),
    tracks=list(picked_item.get("tracks") or []),
    limit=3,
)
st.dataframe(
    picked_hits,
    use_container_width=True,
    hide_index=True,
    column_config=link_column_config() if "url" in picked_hits.columns else None,
)

st.subheader("Stretch / learn next — jobs that ask for this (often skip or learn)")
st.caption("May include rejects — these are stretch/skip examples, not apply targets.")
gap_df = responsibility_job_rows(
    fit.get("stretch_or_learn", []),
    jobs,
    evidence_key="gap",
    evidence_col="gap",
    max_examples=3,
    respect_tracks=False,  # stretch items have no tracks; scan all including rejects
)
gap_cols = [
    c
    for c in [
        "responsibility",
        "gap",
        "action",
        "title",
        "company",
        "location",
        "url",
    ]
    if c in gap_df.columns
]
st.dataframe(
    gap_df[gap_cols],
    use_container_width=True,
    hide_index=True,
    column_config=link_column_config() if "url" in gap_cols else None,
)

st.subheader("Ignore these responsibility types")
for line in fit.get("ignore_responsibilities", []):
    st.write(f"- {line}")
