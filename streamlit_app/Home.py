"""
AI Career Intelligence System — Streamlit Home

Preview dashboard (prefers scored jobs, else live extract).
Six pages in the sidebar.
"""

from pathlib import Path
import sys

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_loader import (
    load_applied_map,
    load_jobs,
    out_of_austin_jobs,
    run_extract_and_transform,
    track_counts,
)

st.set_page_config(
    page_title="AI Career Intelligence",
    page_icon="📊",
    layout="wide",
)

st.title("AI Career Intelligence System (v2)")
st.caption("Clean rewrite — prefers scored jobs (TRANSFORM), else live extract")

col_a, col_b = st.columns([1, 3])
with col_a:
    if st.button(
        "Refresh jobs",
        type="primary",
        help="Run EXTRACT + TRANSFORM. New jobs are appended; old jobs are kept.",
    ):
        with st.spinner("Fetching live jobs and scoring (append mode)…"):
            ok, log = run_extract_and_transform()
        if ok:
            st.success("Jobs refreshed — new listings appended to existing files.")
            with st.expander("Refresh log"):
                st.code(log)
            st.rerun()
        else:
            st.error("Refresh failed — see log below.")
            st.code(log)
with col_b:
    st.caption(
        "Runs extract then transform. **Appends** new jobs to `live_jobs_latest` "
        "(dated snapshots are also kept). Does not wipe your history."
    )

df = load_jobs()
counts = track_counts(df)
out_n = len(out_of_austin_jobs(df))
src = df.attrs.get("jobs_source_file", "unknown")
applied_map = load_applied_map()
applied_n = int(applied_map["applied"].sum()) if not applied_map.empty else 0

st.subheader("Extract at a glance")
st.caption(f"Data file: `{src}`")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total jobs", len(df))
c2.metric("Out of Austin (Page 5)", out_n)
if "expected_track" in df.columns:
    c3.metric("Manufacturing", int(counts.get("manufacturing", 0)))
    c4.metric("Applied (Page 6)", applied_n)
else:
    c3.metric("Sources", len(counts))
    c4.metric("Live mode", "ON" if "live" in src else "sample")

st.info(
    "Use the **left sidebar** to open pages:\n\n"
    "1. Manufacturing Matches\n"
    "2. Corporate BI Matches\n"
    "3. Extract Summary + Reject Reasons\n"
    "4. Responsibility Fit\n"
    "5. Out of Austin TX (includes Remote)\n"
    "6. Applied Tracker — tick jobs you applied to (saves CSV + Excel)"
)

st.markdown(
    """
### How this helps
- **Pages 1–2** = career-track shortlists  
- **Page 3** = noise / rejects  
- **Page 4** = what you match vs learn  
- **Page 5** = geography outside Greater Austin (Remote counted here)  
- **Page 6** = applied checklist → `applied_jobs.csv` + `applied_jobs.xlsx`

### Daily flow
1. On **Home** → click **Refresh jobs** (appends new listings)  
2. Review Pages 1–2  
3. Tick applications on **Page 6** → **Save applied ticks**
"""
)
