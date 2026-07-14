"""Page 6 — Applied Tracker (tick which jobs you applied to)"""

from datetime import datetime, timezone
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data_loader import (
    APPLIED_CSV,
    APPLIED_XLSX,
    link_column_config,
    load_applied_map,
    merge_applied_tracker,
    save_applied_map,
)

st.set_page_config(page_title="Page 6 — Applied Tracker", layout="wide")
st.title("Page 6 — Applied Tracker")
st.caption(
    "Tick jobs you applied to from the Page 1 + Page 2 shortlist. "
    "Save writes **CSV + Excel** under data/processed/."
)

tracker = merge_applied_tracker()
applied_n = int(tracker["applied"].sum()) if not tracker.empty else 0

c1, c2, c3 = st.columns(3)
c1.metric("Shortlist jobs", len(tracker))
c2.metric("Applied (ticked)", applied_n)
c3.metric("Not applied yet", max(len(tracker) - applied_n, 0))

if tracker.empty:
    st.warning("No Page 1/2 jobs yet — click **Refresh jobs** on Home first.")
    st.stop()

show_cols = [
    c
    for c in [
        "applied",
        "title",
        "company",
        "location",
        "expected_track",
        "notes",
        "applied_at",
        "url",
        "job_key",
    ]
    if c in tracker.columns
]
editor_df = tracker[show_cols].copy()
editor_df["applied"] = editor_df["applied"].astype(bool)

st.subheader("Mark applied")
edited = st.data_editor(
    editor_df,
    use_container_width=True,
    hide_index=True,
    disabled=[c for c in show_cols if c not in ("applied", "notes")],
    column_config={
        "applied": st.column_config.CheckboxColumn("Applied?", default=False),
        "notes": st.column_config.TextColumn("Notes", width="medium"),
        "applied_at": st.column_config.TextColumn("Applied at", disabled=True),
        "job_key": st.column_config.TextColumn("Job key", width="small"),
        **(link_column_config() if "url" in show_cols else {}),
    },
    key="applied_tracker_editor",
)

if st.button("Save applied ticks", type="primary"):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    saved = load_applied_map().set_index("job_key")
    rows = []
    for row in edited.itertuples(index=False):
        key = str(getattr(row, "job_key", ""))
        applied = bool(getattr(row, "applied", False))
        notes = str(getattr(row, "notes", "") or "")
        prev_at = ""
        if key in saved.index:
            prev_at = str(saved.loc[key, "applied_at"] or "")
        applied_at = prev_at
        if applied and not prev_at:
            applied_at = now
        if not applied:
            applied_at = ""
        rows.append(
            {
                "job_key": key,
                "applied": applied,
                "applied_at": applied_at,
                "notes": notes,
                "title": str(getattr(row, "title", "") or ""),
                "company": str(getattr(row, "company", "") or ""),
                "location": str(getattr(row, "location", "") or ""),
                "url": str(getattr(row, "url", "") or ""),
                "expected_track": str(getattr(row, "expected_track", "") or ""),
            }
        )
    csv_path, xlsx_path = save_applied_map(pd.DataFrame(rows))
    st.success(f"Saved:\n- `{csv_path}`\n- `{xlsx_path}`")
    st.rerun()

st.caption(f"Tracker files: `{APPLIED_CSV}` and `{APPLIED_XLSX}`")

history = load_applied_map()
if not history.empty:
    st.subheader("Saved applied history (from file)")
    st.dataframe(
        history[history["applied"]],
        use_container_width=True,
        hide_index=True,
        column_config=link_column_config() if "url" in history.columns else None,
    )

with st.expander("How this works"):
    st.markdown(
        """
1. Tick **Applied?** for jobs you submitted.
2. Optional **Notes** (recruiter name, status, etc.).
3. Click **Save applied ticks** → creates/updates:
   - `data/processed/applied_jobs.csv`
   - `data/processed/applied_jobs.xlsx`
4. After Home **Refresh jobs**, ticks stay if the same job key still matches.
5. Old applied rows are kept even if a job drops off the shortlist.
"""
    )
