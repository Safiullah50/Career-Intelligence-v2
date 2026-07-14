"""Page 2 — Corporate BI Matches"""

from pathlib import Path
import sys

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data_loader import (
    corporate_bi_jobs,
    job_table_columns,
    link_column_config,
    load_jobs,
)

st.set_page_config(page_title="Page 2 — Corporate BI", layout="wide")
st.title("Page 2 — Corporate BI Matches")
st.caption(
    "Track B: Data Analyst / BI roles — Austin onsite OR remote (not manufacturing-engineer titles)"
)

df = corporate_bi_jobs(load_jobs())
st.metric("Jobs on this page", len(df))

st.dataframe(
    df[job_table_columns(df)],
    use_container_width=True,
    hide_index=True,
    column_config=link_column_config() if "url" in df.columns else None,
)

st.caption("Click **Open job →** in the Apply / Job link column to open the posting.")

with st.expander("Why these jobs?"):
    st.write(
        "Page 2 is Corporate BI / Data Analyst — both **in-office (Austin)** and **remote**. "
        "It is not remote-only. Manufacturing engineer / industrial engineer roles stay on Page 1."
    )
