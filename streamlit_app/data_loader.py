"""
Shared helpers for the Streamlit Career Intelligence preview app.

Teaching notes:
- load_jobs() reads data/live only (v2 hard rule).
- load_sample_jobs() is for practice notebooks only.
- Page 5 = outside Greater Austin metro (includes Remote).
"""

from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
SAMPLE_CSV = ROOT / "data" / "sample" / "sample_jobs.csv"
LIVE_CSV = ROOT / "data" / "live" / "live_jobs_latest.csv"
SCORED_CSV = ROOT / "data" / "processed" / "scored_jobs.csv"
FIT_PATH = ROOT / "config" / "responsibility_fit.yaml"
FILTERS_PATH = ROOT / "config" / "shared_filters.yaml"


def load_filters() -> dict:
    with FILTERS_PATH.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_jobs() -> pd.DataFrame:
    """
    Streamlit data source priority (v2):
      1) data/processed/scored_jobs.csv  (after TRANSFORM)
      2) data/live/live_jobs_latest.csv  (after EXTRACT only)
    Sample never mixes into Streamlit.
    """
    if SCORED_CSV.exists():
        df = pd.read_csv(SCORED_CSV)
        df.attrs["jobs_source_file"] = "data/processed/scored_jobs.csv"
        return df
    if not LIVE_CSV.exists():
        raise FileNotFoundError(
            f"Missing scored and live files.\n"
            f"Run: python src/extract_live.py\n"
            f"Then: python src/transform_score.py"
        )
    df = pd.read_csv(LIVE_CSV)
    df.attrs["jobs_source_file"] = "data/live/live_jobs_latest.csv"
    return df

def load_sample_jobs() -> pd.DataFrame:
    """Practice file only — used by sample notebook, not Streamlit."""
    df = pd.read_csv(SAMPLE_CSV)
    df.attrs["jobs_source_file"] = "data/sample/sample_jobs.csv"
    return df


def _blob(row: pd.Series) -> str:
    return f"{row.get('title', '')} {row.get('description', '')}".lower()


def _has_any(text: str, phrases: list[str]) -> bool:
    return any(p.lower() in text for p in phrases)


def manufacturing_jobs(df: pd.DataFrame) -> pd.DataFrame:
    """
    Page 1: Manufacturing analytics track.

    After TRANSFORM, uses expected_track.
    Before TRANSFORM, falls back to keyword heuristic.
    """
    if "expected_track" in df.columns:
        return df[df["expected_track"].isin(["manufacturing", "both"])].copy()

    mfg_signals = [
        "manufacturing",
        "mes",
        "oee",
        "yield",
        "scrap",
        "downtime",
        "throughput",
        "industrial engineer",
        "manufacturing engineer",
        "process engineer",
        "quality data",
        "gauge r&r",
        "spc",
        "fab",
        "semiconductor",
        "production analytics",
        "shop floor",
    ]
    mask = df.apply(lambda r: _has_any(_blob(r), mfg_signals), axis=1)
    return df.loc[mask].copy()


def corporate_bi_jobs(df: pd.DataFrame) -> pd.DataFrame:
    """
    Page 2: Corporate BI / Data Analyst track.

    Includes Austin onsite OR remote after TRANSFORM via expected_track.
    Manufacturing engineer titles should be manufacturing, not here.
    """
    if "expected_track" in df.columns:
        return df[df["expected_track"].isin(["corporate_bi", "both"])].copy()

    bi_signals = [
        "data analyst",
        "business intelligence",
        "bi analyst",
        "bi developer",
        "power bi",
        "tableau",
        "reporting analyst",
        "analytics analyst",
        "dashboard",
        "business analyst",
        "data scientist",
        "insights analyst",
    ]
    mfg_exclude_titles = [
        "manufacturing engineer",
        "industrial engineer",
        "process engineer",
        "equipment engineer",
        "maintenance",
        "technician",
        "field service",
    ]

    def keep_row(row: pd.Series) -> bool:
        title = str(row.get("title", "")).lower()
        blob = _blob(row)
        if _has_any(title, mfg_exclude_titles):
            return False
        return _has_any(blob, bi_signals)

    mask = df.apply(keep_row, axis=1)
    return df.loc[mask].copy()


def reject_jobs(df: pd.DataFrame) -> pd.DataFrame:
    """Page 3: rejected sample jobs with reasons."""
    if "expected_track" not in df.columns:
        return df.iloc[0:0].copy()
    return df[df["expected_track"] == "reject"].copy()


def is_greater_austin(location: str, metro_keywords: list[str]) -> bool:
    """True only for Austin metro cities — Remote does NOT count as Austin."""
    loc = (location or "").lower()
    return any(k.lower() in loc for k in metro_keywords)


def out_of_austin_jobs(df: pd.DataFrame) -> pd.DataFrame:
    """
    Page 5: jobs outside Greater Austin TX.

    Includes Remote / Canada / other states — anything not clearly Austin metro.
    """
    filters = load_filters()
    metro = filters.get("locations_austin_metro") or [
        "austin",
        "round rock",
        "pflugerville",
        "hutto",
        "georgetown",
        "leander",
        "cedar park",
        "taylor",
    ]
    mask = ~df["location"].fillna("").astype(str).map(
        lambda loc: is_greater_austin(loc, metro)
    )
    return df.loc[mask].copy()


def track_counts(df: pd.DataFrame) -> pd.Series:
    """Count jobs in each expected_track (sample) or by source (live)."""
    if "expected_track" in df.columns:
        return df["expected_track"].value_counts()
    if "source" in df.columns:
        return df["source"].value_counts()
    return pd.Series(dtype=int)


def load_responsibility_fit() -> dict:
    """Load Page 4 YAML (what Safi matches vs should learn)."""
    with FIT_PATH.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def jobs_for_keywords(df: pd.DataFrame, keywords: list[str]) -> pd.DataFrame:
    """Find jobs whose title or description mention any keyword."""
    if not keywords:
        return df.iloc[0:0].copy()

    text = (
        df["title"].fillna("").astype(str) + " " + df.get("description", pd.Series([""] * len(df))).fillna("").astype(str)
    ).str.lower()

    mask = False
    for kw in keywords:
        mask = mask | text.str.contains(kw.lower(), regex=False)

    cols = [
        c
        for c in [
            "external_id",
            "job_id",
            "title",
            "company",
            "location",
            "expected_track",
            "score_manufacturing",
            "score_corporate_bi",
            "url",
        ]
        if c in df.columns
    ]
    return df.loc[mask, cols].copy()


def format_job_links(jobs: pd.DataFrame) -> str:
    """Turn matching jobs into a short 'Title @ Company' list for the table."""
    if jobs.empty:
        return "(none in current sample)"
    parts = [f"{row.title} @ {row.company}" for row in jobs.itertuples(index=False)]
    return " | ".join(parts)


def _rank_score(hits: pd.DataFrame, tracks: list[str]) -> pd.Series:
    """Pick the score column that matches this responsibility's tracks."""
    mfg = hits["score_manufacturing"] if "score_manufacturing" in hits.columns else 0
    bi = hits["score_corporate_bi"] if "score_corporate_bi" in hits.columns else 0
    tracks_l = {t.lower() for t in tracks}
    if tracks_l <= {"manufacturing", "both"} or tracks_l == {"manufacturing"}:
        return pd.Series(mfg, index=hits.index).fillna(0)
    if tracks_l <= {"corporate_bi", "both"} or tracks_l == {"corporate_bi"}:
        return pd.Series(bi, index=hits.index).fillna(0)
    # mixed tracks → best of either score
    return pd.concat(
        [pd.Series(mfg, index=hits.index).fillna(0), pd.Series(bi, index=hits.index).fillna(0)],
        axis=1,
    ).max(axis=1)


def top_jobs_for_keywords(
    df: pd.DataFrame,
    keywords: list[str],
    *,
    tracks: list[str] | None = None,
    limit: int = 3,
) -> pd.DataFrame:
    """Keyword hits, optionally filtered by tracks, capped to strongest examples."""
    pool = df
    tracks = list(tracks or [])
    if tracks and "expected_track" in df.columns:
        allowed = set(tracks)
        if "both" in allowed:
            allowed.update({"manufacturing", "corporate_bi"})
        pool = df[df["expected_track"].isin(allowed)]
    hits = jobs_for_keywords(pool, keywords)
    if hits.empty or not limit:
        return hits
    hits = hits.assign(_rank=_rank_score(hits, tracks))
    return hits.sort_values("_rank", ascending=False).head(limit).drop(columns=["_rank"])


def responsibility_job_rows(
    items: list[dict],
    job_pool: pd.DataFrame,
    *,
    evidence_key: str = "evidence",
    evidence_col: str = "your_evidence",
    max_examples: int = 3,
    respect_tracks: bool = True,
) -> pd.DataFrame:
    """
    Expand each responsibility into example jobs with title / company / location.

    Keeps Page 4 aligned with Pages 1–2:
    - optional filter by YAML `tracks` vs job `expected_track`
    - top N examples by score (not every broad keyword hit)
    """
    rows: list[dict] = []
    for item in items:
        tracks = list(item.get("tracks") or [])
        hits = top_jobs_for_keywords(
            job_pool,
            item.get("keywords", []),
            tracks=tracks if respect_tracks else None,
            limit=max_examples,
        )

        base = {
            "responsibility": item["responsibility"],
            evidence_col: item.get(evidence_key, ""),
        }
        if tracks:
            base["tracks"] = ", ".join(tracks)
        if "gap" in item:
            base["gap"] = item["gap"]
        if "action" in item:
            base["action"] = item["action"]

        if hits.empty:
            rows.append(
                {
                    **base,
                    "title": "(none in current extract)",
                    "company": "",
                    "location": "",
                    "url": "",
                }
            )
            continue

        for job in hits.itertuples(index=False):
            rows.append(
                {
                    **base,
                    "title": getattr(job, "title", ""),
                    "company": getattr(job, "company", ""),
                    "location": getattr(job, "location", ""),
                    "url": getattr(job, "url", "") if "url" in hits.columns else "",
                }
            )

    if not rows:
        return pd.DataFrame(
            columns=[
                "responsibility",
                evidence_col,
                "title",
                "company",
                "location",
                "url",
            ]
        )
    return pd.DataFrame(rows)


def job_table_columns(df: pd.DataFrame | None = None) -> list[str]:
    """Standard columns including clickable apply URL (only those that exist)."""
    preferred = [
        "external_id",
        "job_id",
        "title",
        "company",
        "location",
        "is_remote",
        "url",
        "source",
        "reject_reason",
        "review_notes",
        "expected_track",
        "description",
    ]
    if df is None:
        return preferred
    return [c for c in preferred if c in df.columns]


def reject_table_columns(df: pd.DataFrame) -> list[str]:
    """Page 3 columns — works for sample (job_id/review_notes) and scored (external_id/reject_reason)."""
    preferred = [
        "external_id",
        "job_id",
        "title",
        "company",
        "location",
        "url",
        "reject_reason",
        "review_notes",
    ]
    return [c for c in preferred if c in df.columns]


def link_column_config():
    """Streamlit config so the url column becomes a clickable Apply link."""
    import streamlit as st

    return {
        "url": st.column_config.LinkColumn(
            "Apply / Job link",
            help="Click to open the job posting in your browser",
            display_text="Open job →",
            width="small",
        )
    }


# ---------------------------------------------------------------------------
# Refresh pipeline + applied-job tracker
# ---------------------------------------------------------------------------

APPLIED_CSV = ROOT / "data" / "processed" / "applied_jobs.csv"
APPLIED_XLSX = ROOT / "data" / "processed" / "applied_jobs.xlsx"


def run_extract_and_transform() -> tuple[bool, str]:
    """
    Run EXTRACT then TRANSFORM so Streamlit can show fresh jobs.
    Returns (ok, log_text).
    """
    import subprocess
    import sys

    logs: list[str] = []
    scripts = [
        ROOT / "src" / "extract_live.py",
        ROOT / "src" / "transform_score.py",
    ]
    for script in scripts:
        if not script.exists():
            return False, f"Missing script: {script}"
        proc = subprocess.run(
            [sys.executable, str(script)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        logs.append(f"=== {script.name} (exit {proc.returncode}) ===")
        if proc.stdout:
            logs.append(proc.stdout.strip())
        if proc.stderr:
            logs.append(proc.stderr.strip())
        if proc.returncode != 0:
            return False, "\n".join(logs)
    return True, "\n".join(logs)


def job_key_series(df: pd.DataFrame) -> pd.Series:
    """Stable id for applied tracking (prefers external_id+source, else url, else title@company)."""
    if "external_id" in df.columns and "source" in df.columns:
        eid = df["external_id"].fillna("").astype(str)
        src = df["source"].fillna("").astype(str)
        key = src + "::" + eid
        blank = (eid == "") | (src == "")
    else:
        key = pd.Series([""] * len(df), index=df.index)
        blank = pd.Series([True] * len(df), index=df.index)

    if "url" in df.columns:
        url = df["url"].fillna("").astype(str)
        key = key.where(~blank, url)
        blank = blank & (url == "")

    if "title" in df.columns:
        title = df["title"].fillna("").astype(str)
    else:
        title = pd.Series([""] * len(df), index=df.index)
    if "company" in df.columns:
        company = df["company"].fillna("").astype(str)
    else:
        company = pd.Series([""] * len(df), index=df.index)
    fallback = title + " @ " + company
    return key.where(~blank, fallback)


def load_applied_map() -> pd.DataFrame:
    """Saved applied ticks (CSV preferred; creates empty frame if missing)."""
    cols = [
        "job_key",
        "applied",
        "applied_at",
        "notes",
        "title",
        "company",
        "location",
        "url",
        "expected_track",
    ]
    if not APPLIED_CSV.exists():
        return pd.DataFrame(columns=cols)
    df = pd.read_csv(APPLIED_CSV)
    for col in cols:
        if col not in df.columns:
            df[col] = False if col == "applied" else ""
    df["applied"] = df["applied"].astype(bool)
    for col in ["notes", "applied_at", "title", "company", "location", "url", "expected_track", "job_key"]:
        df[col] = df[col].fillna("").astype(str)
    return df[cols].drop_duplicates(subset=["job_key"], keep="last")


def save_applied_map(applied_df: pd.DataFrame) -> tuple[Path, Path]:
    """
    Persist applied tracker to CSV + Excel.
    Merges with prior file so historical applied rows are never deleted.
    """
    APPLIED_CSV.parent.mkdir(parents=True, exist_ok=True)
    cols = [
        "job_key",
        "applied",
        "applied_at",
        "notes",
        "title",
        "company",
        "location",
        "url",
        "expected_track",
    ]
    incoming = applied_df.copy()
    for col in cols:
        if col not in incoming.columns:
            incoming[col] = False if col == "applied" else ""
    incoming["applied"] = incoming["applied"].astype(bool)
    for col in ["notes", "applied_at", "title", "company", "location", "url", "expected_track", "job_key"]:
        incoming[col] = incoming[col].fillna("").astype(str)

    prior = load_applied_map()
    # Keep prior rows not in this save batch (e.g. jobs no longer on shortlist)
    incoming_keys = set(incoming["job_key"].tolist())
    prior_only = prior[~prior["job_key"].isin(incoming_keys)]
    out = pd.concat([prior_only, incoming[cols]], ignore_index=True)
    out = out.drop_duplicates(subset=["job_key"], keep="last")
    # Keep applied rows and any row with notes
    keep = out["applied"] | (out["notes"].str.len() > 0)
    out = out.loc[keep, cols]

    out.to_csv(APPLIED_CSV, index=False)
    out.to_excel(APPLIED_XLSX, index=False)
    return APPLIED_CSV, APPLIED_XLSX


def apply_target_jobs(df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Page 1+2 pool for the applied tracker."""
    if df is None:
        df = load_jobs()
    if "expected_track" in df.columns:
        return df[df["expected_track"].isin(["manufacturing", "corporate_bi", "both"])].copy()
    mfg = manufacturing_jobs(df)
    bi = corporate_bi_jobs(df)
    return pd.concat([mfg, bi], ignore_index=True).drop_duplicates()


def merge_applied_tracker(df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Jobs from Pages 1–2 with applied / notes columns merged from disk."""
    jobs = apply_target_jobs(df)
    if jobs.empty:
        return pd.DataFrame(
            columns=[
                "job_key",
                "applied",
                "applied_at",
                "notes",
                "title",
                "company",
                "location",
                "expected_track",
                "url",
            ]
        )

    jobs = jobs.copy()
    jobs["job_key"] = job_key_series(jobs)
    saved = load_applied_map()[
        ["job_key", "applied", "applied_at", "notes"]
    ]
    merged = jobs.merge(saved, on="job_key", how="left")
    merged["applied"] = merged["applied"].fillna(False).astype(bool)
    merged["applied_at"] = merged["applied_at"].fillna("").astype(str)
    merged["notes"] = merged["notes"].fillna("").astype(str)
    return merged
