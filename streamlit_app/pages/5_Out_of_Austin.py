"""Page 5 — Out of Austin TX (includes Remote)"""

from pathlib import Path
import sys

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data_loader import (
    job_table_columns,
    link_column_config,
    load_jobs,
    out_of_austin_jobs,
)

st.set_page_config(page_title="Page 5 — Out of Austin", layout="wide")
st.title("Page 5 — Out of Austin, TX")
st.caption(
    "Jobs NOT in Greater Austin metro — includes Remote, other US cities, and international"
)

df_all = load_jobs()
df = out_of_austin_jobs(df_all)

st.metric("Jobs on this page", len(df))
st.metric("Total in extract", len(df_all))

st.info(
    "Greater Austin metro = Austin, Round Rock, Pflugerville, Hutto, Georgetown, "
    "Leander, Cedar Park, Taylor.\n\n"
    "**Remote is treated as out of Austin on this page** so you can see non-local options separately."
)

if df.empty:
    st.warning("No out-of-Austin jobs in the current extract.")
else:
    st.dataframe(
        df[job_table_columns(df)],
        use_container_width=True,
        hide_index=True,
        column_config=link_column_config() if "url" in df.columns else None,
    )

with st.expander("Why this page exists"):
    st.write(
        "Pages 1–2 focus on roles that fit your career tracks. "
        "Page 5 shows geography outside your primary Austin metro target — "
        "including remote — so you can decide case-by-case without mixing them into the Austin shortlist."
    )
