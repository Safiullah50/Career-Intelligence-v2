"""Page 1 — Manufacturing Matches"""

from pathlib import Path
import sys

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data_loader import (
    job_table_columns,
    link_column_config,
    load_jobs,
    manufacturing_jobs,
)

st.set_page_config(page_title="Page 1 — Manufacturing", layout="wide")
st.title("Page 1 — Manufacturing Matches")
st.caption("Track A (primary): manufacturing + both")

df = manufacturing_jobs(load_jobs())
st.metric("Jobs on this page", len(df))
st.caption("To fetch new jobs, use **Refresh jobs** on the Home page.")

st.dataframe(
    df[job_table_columns(df)],
    use_container_width=True,
    hide_index=True,
    column_config=link_column_config() if "url" in df.columns else None,
)

st.caption("Click **Open job →** in the Apply / Job link column to open the posting.")

with st.expander("Why these jobs?"):
    st.write(
        "These roles use manufacturing knowledge + SQL/BI/KPIs — "
        "your Tesla/Samsung edge. Apply here first when scores are strong."
    )
