"""
TRANSFORM step — Career Intelligence v2
=======================================
What this script does (learning path):

1) LOAD live extract CSV  (input from EXTRACT)
2) CLEAN / normalize text
3) HARD FILTERS (ignore titles like technician)
4) SCORE Track A (Manufacturing) and Track B (Corporate BI)
5) ASSIGN primary track + why_fit text
6) SAVE to data/processed/scored_jobs.csv  (for Streamlit)

We are NOT calling job APIs here.
We are NOT building Streamlit here.
TRANSFORM = turn raw live rows into scored rows.

Run (VS Code Desktop terminal):
    cd "C:\\Users\\safiu\\Desktop\\Cursor\\Career-Intelligence-v2"
    python src/transform_score.py
"""

from __future__ import annotations

from pathlib import Path
from datetime import datetime, timezone

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
LIVE_CSV = ROOT / "data" / "live" / "live_jobs_latest.csv"
OUT_DIR = ROOT / "data" / "processed"
OUT_CSV = OUT_DIR / "scored_jobs.csv"
OUT_XLSX = OUT_DIR / "scored_jobs.xlsx"

MFG_PROFILE = ROOT / "config" / "profile_manufacturing.yaml"
BI_PROFILE = ROOT / "config" / "profile_corporate_bi.yaml"
FILTERS = ROOT / "config" / "shared_filters.yaml"


# ---------------------------------------------------------------------------
# 1) Small helpers — teach these first
# ---------------------------------------------------------------------------

def load_yaml(path: Path) -> dict:
    """Read a YAML config file into a Python dict."""
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def blob_text(title: str, description: str) -> str:
    """
    Combine title + description into one lowercase string for keyword search.

    Why: scoring looks for words like 'sql' or 'mes' in either field.
    """
    return f"{title or ''} {description or ''}".lower()


def count_hits(text: str, phrases: list[str]) -> tuple[int, list[str]]:
    """
    Count how many phrases appear in text.

    Returns:
      (hit_count, list_of_matched_phrases)
    """
    matched = [p for p in phrases if p.lower() in text]
    return len(matched), matched


def has_any(text: str, phrases: list[str]) -> bool:
    """True if at least one phrase is found in text."""
    return any(p.lower() in text for p in phrases)


# ---------------------------------------------------------------------------
# 2) Hard filters
# ---------------------------------------------------------------------------

def hard_reject_reason(title: str, filters: dict) -> str | None:
    """
    If the title is clearly not for Safi's target path, return a reject reason.
    Otherwise return None (job may continue to scoring).
    """
    title_l = (title or "").lower()
    for bad in filters.get("ignore_title_keywords", []):
        if bad.lower() in title_l:
            return f"ignore_title:{bad}"
    return None


def location_flags(location: str, filters: dict) -> dict:
    """
    Flag geography for Pages 1–2 vs Page 5.

    - is_austin_metro: Greater Austin cities only
    - is_remote_like: remote / wfh wording
    - is_primary_geo: Austin metro OR remote (allowed for apply shortlists)
    """
    loc = (location or "").lower()
    metro = filters.get("locations_austin_metro", [])
    allow = filters.get("locations_allow", [])
    is_austin = any(k.lower() in loc for k in metro)
    is_remote = any(
        k.lower() in loc
        for k in ["remote", "work from home", "wfh", "flexible"]
    ) or any(k.lower() in loc for k in allow if k.lower() in {"remote", "work from home", "wfh"})
    # also treat empty weird locations carefully
    is_primary = is_austin or is_remote or any(k.lower() in loc for k in allow)
    return {
        "is_austin_metro": int(is_austin),
        "is_remote_like": int(is_remote),
        "is_primary_geo": int(is_primary),
        "is_out_of_austin": int(not is_austin),  # Page 5 definition (includes remote)
    }


# ---------------------------------------------------------------------------
# 3) Scoring one track
# ---------------------------------------------------------------------------

def score_track(
    title: str,
    description: str,
    company: str,
    profile: dict,
    filters: dict,
    *,
    company_mode: str = "tiers",
) -> dict:
    """
    Score one job for ONE track (manufacturing OR corporate_bi).

    Points (simple teaching model):
      + title matches          (strong)
      + skill keyword matches  (medium)
      + company boost          (small)
      - seniority penalties    (soft)

    Returns a dict with score breakdown + matched skills + why text.
    """
    text = blob_text(title, description)
    title_l = (title or "").lower()
    company_l = (company or "").lower()

    title_phrases = profile.get("target_titles", [])
    skill_phrases = profile.get("skills_keywords", [])

    title_hits, title_matched = count_hits(title_l, title_phrases)
    # Also allow title phrases to match inside full text (weaker)
    text_title_hits, text_title_matched = count_hits(text, title_phrases)
    skill_hits, skill_matched = count_hits(text, skill_phrases)

    # Company points
    company_points = 0
    company_note = ""
    if company_mode == "tiers":
        tiers = profile.get("company_tiers") or {}
        # YAML may load keys as ints
        for tier, names in tiers.items():
            for name in names or []:
                if name.lower() in company_l:
                    # Tier 1 worth more
                    t = int(tier)
                    company_points = max(company_points, max(1, 6 - t))
                    company_note = f"tier{t}:{name}"
                    break
    else:
        for name in profile.get("company_boost_keywords", []) or []:
            if name.lower() in company_l:
                company_points = 2
                company_note = f"boost:{name}"
                break

    # Seniority penalty (soft — don't auto-reject senior analyst wording lightly)
    penalty = 0
    pen_matched = []
    for p in filters.get("seniority_penalty_keywords", []):
        if p.lower() in title_l:
            penalty += 3
            pen_matched.append(p)

    # Weighted score (0–100-ish)
    score = (
        title_hits * 18
        + min(text_title_hits, 2) * 6
        + min(skill_hits, 8) * 5
        + company_points * 4
        - penalty
    )
    score = max(0, min(100, score))

    why_parts = []
    if title_matched:
        why_parts.append("title:" + ", ".join(title_matched[:3]))
    if skill_matched:
        why_parts.append("skills:" + ", ".join(skill_matched[:6]))
    if company_note:
        why_parts.append(company_note)
    if pen_matched:
        why_parts.append("penalty:" + ", ".join(pen_matched[:3]))

    return {
        "score": float(score),
        "title_points": float(title_hits * 18),
        "skill_points": float(min(skill_hits, 8) * 5),
        "company_points": float(company_points * 4),
        "penalty_points": float(penalty),
        "matched_skills": ", ".join(skill_matched[:10]),
        "why": "; ".join(why_parts) if why_parts else "low keyword overlap",
    }


# ---------------------------------------------------------------------------
# 4) Assign primary track from two scores
# ---------------------------------------------------------------------------

def assign_track(mfg_score: float, bi_score: float, hard_reject: str | None) -> str:
    """
    Decide expected_track for Streamlit Pages 1–2.

      reject        → hard title reject OR both scores very low
      manufacturing → mfg clearly higher
      corporate_bi  → bi clearly higher
      both          → both reasonably strong
    """
    if hard_reject:
        return "reject"
    if mfg_score < 12 and bi_score < 12:
        return "reject"
    if mfg_score >= 20 and bi_score >= 20 and abs(mfg_score - bi_score) <= 10:
        return "both"
    if mfg_score >= bi_score:
        return "manufacturing" if mfg_score >= 12 else "reject"
    return "corporate_bi" if bi_score >= 12 else "reject"


# ---------------------------------------------------------------------------
# 5) Transform one row → scored row
# ---------------------------------------------------------------------------

def transform_row(row: pd.Series, mfg_prof: dict, bi_prof: dict, filters: dict) -> dict:
    """Apply filters + dual scoring to a single live job row."""
    title = str(row.get("title", "") or "")
    desc = str(row.get("description", "") or "")
    company = str(row.get("company", "") or "")
    location = str(row.get("location", "") or "")

    reject = hard_reject_reason(title, filters)
    geo = location_flags(location, filters)

    mfg = score_track(title, desc, company, mfg_prof, filters, company_mode="tiers")
    bi = score_track(title, desc, company, bi_prof, filters, company_mode="boost")

    track = assign_track(mfg["score"], bi["score"], reject)

    # Manufacturing engineer titles lean manufacturing even if BI keywords exist
    title_l = title.lower()
    if any(x in title_l for x in ["manufacturing engineer", "industrial engineer"]):
        if track == "corporate_bi":
            track = "manufacturing"
        elif track == "both":
            track = "manufacturing"

    why_primary = mfg["why"] if track in {"manufacturing", "both"} else bi["why"]
    if track == "both":
        why_primary = f"MFG({mfg['why']}) | BI({bi['why']})"
    if reject:
        why_primary = reject

    out = dict(row)  # keep original extract fields
    out.update(
        {
            "expected_track": track,
            "score_manufacturing": mfg["score"],
            "score_corporate_bi": bi["score"],
            "why_manufacturing": mfg["why"],
            "why_corporate_bi": bi["why"],
            "why_fit": why_primary,
            "matched_skills_mfg": mfg["matched_skills"],
            "matched_skills_bi": bi["matched_skills"],
            "reject_reason": reject or "",
            **geo,
            "scored_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        }
    )
    return out


# ---------------------------------------------------------------------------
# 6) Main pipeline
# ---------------------------------------------------------------------------

def main() -> None:
    print("TRANSFORM starting...")
    if not LIVE_CSV.exists():
        raise SystemExit(f"Missing live extract: {LIVE_CSV}\nRun: python src/extract_live.py")

    mfg_prof = load_yaml(MFG_PROFILE)
    bi_prof = load_yaml(BI_PROFILE)
    filters = load_yaml(FILTERS)

    live = pd.read_csv(LIVE_CSV)
    print(f"Loaded live jobs: {len(live)}")

    scored_rows = [
        transform_row(row, mfg_prof, bi_prof, filters)
        for _, row in live.iterrows()
    ]
    scored = pd.DataFrame(scored_rows)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    dated_csv = OUT_DIR / f"scored_jobs_{stamp}.csv"
    dated_xlsx = OUT_DIR / f"scored_jobs_{stamp}.xlsx"

    # Dated snapshot keeps history; latest files are rebuilt from full live set
    scored.to_csv(dated_csv, index=False)
    scored.to_excel(dated_xlsx, index=False)
    scored.to_csv(OUT_CSV, index=False)
    scored.to_excel(OUT_XLSX, index=False)

    print("Saved:")
    print(f"  {OUT_CSV}  ({len(scored)} jobs from accumulated live)")
    print(f"  {OUT_XLSX}")
    print(f"  dated: {dated_csv.name}")
    print()
    print("Track counts:")
    print(scored["expected_track"].value_counts().to_string())
    print()
    print("NEXT:")
    print("  1) Review data/processed/scored_jobs.csv")
    print("  2) Restart Streamlit — Pages 1–2 now use expected_track from scored file")
    print("  3) Say if any track looks wrong (we can tune weights)")


if __name__ == "__main__":
    main()
