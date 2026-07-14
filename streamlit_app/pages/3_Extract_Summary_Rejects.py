"""Page 3 — Extract Summary + Reject Reasons"""

from pathlib import Path
import sys

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data_loader import load_jobs, link_column_config, reject_jobs, reject_table_columns, track_counts

st.set_page_config(page_title="Page 3 — Summary & Rejects", layout="wide")
st.title("Page 3 — Extract Summary & Reject Reasons")
st.caption("Counts by expected_track + why rejects are out")

df = load_jobs()
counts = track_counts(df)

st.subheader("Jobs by expected_track")
if counts.empty:
    st.warning("No track counts yet — run TRANSFORM (`python src/transform_score.py`) first.")
else:
    count_df = counts.rename_axis("expected_track").reset_index(name="count")
    st.dataframe(count_df, use_container_width=True, hide_index=True)
    st.bar_chart(counts)

    # Detail list so you can scan title / company / location per track
    detail_cols = [
        c
        for c in ["title", "company", "location", "expected_track", "url"]
        if c in df.columns
    ]
    if detail_cols:
        st.caption("All jobs — title, company, location by track")
        detail = df[detail_cols].copy()
        if "expected_track" in detail.columns:
            detail = detail.sort_values("expected_track")
        st.dataframe(
            detail,
            use_container_width=True,
            hide_index=True,
            column_config=link_column_config() if "url" in detail.columns else None,
        )

st.subheader("Reject jobs — reasons")
rejects = reject_jobs(df)

if rejects.empty:
    st.info(
        "No reject rows in the current file. "
        "After TRANSFORM, jobs with `expected_track == reject` appear here."
    )
else:
    show = rejects[reject_table_columns(rejects)].copy()
    # Sample CSV uses review_notes; scored CSV already has reject_reason
    if "review_notes" in show.columns and "reject_reason" not in show.columns:
        show = show.rename(columns={"review_notes": "reject_reason"})
    elif "review_notes" in show.columns:
        show = show.drop(columns=["review_notes"])

    st.dataframe(
        show,
        use_container_width=True,
        hide_index=True,
        column_config=link_column_config() if "url" in show.columns else None,
    )

    st.info(
        f"Filtered out **{len(rejects)}** of **{len(df)}** jobs. "
        "This is the noise your monitor should hide every day."
    )

with st.expander("Reject categories (teaching)"):
    st.markdown(
        """
| Pattern | Example |
|---------|---------|
| Technician title | Process Engineering Technician |
| Maintenance | Equipment Maintenance Technician |
| Wrong location | Data Engineer in Seattle |
| Field service | Field Service Engineer |
| Too senior | Senior Analytics Manager (10+ years) |
| Clinical | Clinical Data Analyst |
"""
    )
