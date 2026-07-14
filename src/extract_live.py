"""
STEP: LIVE EXTRACT (real apply links)
------------------------------------
What this script does:
1) Calls free public job APIs (Remotive, RemoteOK, Greenhouse boards)
2) Keeps only analytics / BI / manufacturing-ish postings (soft keyword filter)
3) Saves CSV + Excel with REAL urls for you to review

We are NOT scraping LinkedIn.
We are NOT fully scoring yet (that is TRANSFORM).
Extract only → you review the file.

Run (from project folder):
    python src/extract_live.py

VS Code Desktop terminal steps: see docs/07-live-job-extract.md
"""

from __future__ import annotations

import re
import html
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus
from urllib.request import Request, urlopen
import json

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "live_sources.yaml"
OUT_DIR = ROOT / "data" / "live"


def load_config() -> dict:
    with CONFIG_PATH.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def http_get_json(url: str, headers: dict | None = None) -> Any:
    """GET JSON from a public API. Teaching: urllib = built-in HTTP client."""
    req = Request(url, headers=headers or {"User-Agent": "AI-Career-Intelligence/1.0"})
    with urlopen(req, timeout=45) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def strip_html(text: str) -> str:
    """Remove HTML tags from job descriptions for easier reading in Excel/CSV."""
    if not text:
        return ""
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:2000]  # keep file readable


def text_has_any(text: str, phrases: list[str]) -> bool:
    t = (text or "").lower()
    return any(p.lower() in t for p in phrases)


def normalize_row(
    *,
    source: str,
    external_id: str,
    title: str,
    company: str,
    location: str,
    is_remote: int,
    description: str,
    url: str,
    posted_at: str = "",
) -> dict:
    return {
        "source": source,
        "external_id": str(external_id),
        "title": title.strip(),
        "company": company.strip(),
        "location": location.strip() or "Remote",
        "is_remote": int(is_remote),
        "description": strip_html(description),
        "url": url.strip(),
        "posted_at": posted_at,
        "collected_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    }


def fetch_remotive(cfg: dict) -> list[dict]:
    """Remotive public API — real job URLs (attribute Remotive)."""
    if not cfg.get("remotive", {}).get("enabled", True):
        return []

    base = cfg["remotive"]["base_url"]
    rows: list[dict] = []
    seen: set[str] = set()

    categories = cfg["remotive"].get("categories") or []
    search_terms = cfg["remotive"].get("search_terms") or []
    limit_cat = int(cfg["remotive"].get("limit_per_category", 100))
    limit_search = int(cfg["remotive"].get("limit_per_search", 50))

    requests: list[tuple[str, str]] = []
    for cat in categories:
        requests.append(
            (f"category:{cat}", f"{base}?category={quote_plus(cat)}&limit={limit_cat}")
        )
    for term in search_terms:
        requests.append(
            (f"search:{term}", f"{base}?search={quote_plus(term)}&limit={limit_search}")
        )

    if not requests:
        requests.append(("all", f"{base}?limit=100"))

    for label, url in requests:
        try:
            data = http_get_json(url)
        except Exception as exc:  # noqa: BLE001
            print(f"  Remotive {label} failed: {exc}")
            continue

        for job in data.get("jobs", []):
            jid = str(job.get("id", ""))
            if jid in seen:
                continue
            seen.add(jid)
            rows.append(
                normalize_row(
                    source="remotive",
                    external_id=jid,
                    title=job.get("title") or "",
                    company=job.get("company_name") or "",
                    location=job.get("candidate_required_location") or "Remote",
                    is_remote=1,
                    description=job.get("description") or "",
                    url=job.get("url") or "",
                    posted_at=job.get("publication_date") or "",
                )
            )
        print(f"  Remotive {label}: {len(data.get('jobs', []))} raw hits")

    return rows


def fetch_remoteok(cfg: dict) -> list[dict]:
    """RemoteOK public API — real apply URLs."""
    if not cfg.get("remoteok", {}).get("enabled", True):
        return []

    headers = {
        "User-Agent": cfg["remoteok"].get(
            "user_agent", "AI-Career-Intelligence-System/1.0"
        )
    }
    try:
        data = http_get_json(cfg["remoteok"]["base_url"], headers=headers)
    except Exception as exc:  # noqa: BLE001
        print(f"  RemoteOK failed: {exc}")
        return []

    rows: list[dict] = []
    for item in data:
        if not isinstance(item, dict) or "id" not in item:
            continue  # first element is often a legal notice
        # prefer apply url, else listing url
        apply_url = item.get("apply_url") or item.get("url") or ""
        if apply_url and apply_url.startswith("/"):
            apply_url = "https://remoteok.com" + apply_url
        rows.append(
            normalize_row(
                source="remoteok",
                external_id=str(item.get("id")),
                title=item.get("position") or item.get("title") or "",
                company=item.get("company") or "",
                location=item.get("location") or "Remote",
                is_remote=1,
                description=item.get("description") or " ".join(item.get("tags") or []),
                url=apply_url,
                posted_at=str(item.get("date") or item.get("posted") or ""),
            )
        )
    print(f"  RemoteOK: {len(rows)} raw hits")
    return rows


def fetch_manual_seed() -> list[dict]:
    """Load hand-curated REAL Austin/relevant job links from YAML."""
    path = ROOT / "config" / "manual_seed_jobs.yaml"
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    rows: list[dict] = []
    for job in data.get("jobs", []):
        rows.append(
            normalize_row(
                source=job.get("source") or "manual_seed",
                external_id=job.get("external_id") or job.get("url", ""),
                title=job.get("title") or "",
                company=job.get("company") or "",
                location=job.get("location") or "",
                is_remote=int(job.get("is_remote") or 0),
                description=job.get("description") or "",
                url=job.get("url") or "",
                posted_at="",
            )
        )
    print(f"  Manual seed: {len(rows)} curated real links")
    return rows


def fetch_greenhouse(cfg: dict) -> list[dict]:
    """Greenhouse public board API — company career jobs with absolute URLs."""
    if not cfg.get("greenhouse_boards", {}).get("enabled", True):
        return []

    rows: list[dict] = []
    for board in cfg["greenhouse_boards"].get("boards", []):
        api = f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true"
        try:
            data = http_get_json(api)
        except Exception as exc:  # noqa: BLE001
            print(f"  Greenhouse '{board}' skipped: {exc}")
            continue

        jobs = data.get("jobs", [])
        for job in jobs:
            abs_url = job.get("absolute_url") or ""
            loc = ""
            if job.get("location") and isinstance(job["location"], dict):
                loc = job["location"].get("name") or ""
            rows.append(
                normalize_row(
                    source=f"greenhouse:{board}",
                    external_id=str(job.get("id", "")),
                    title=job.get("title") or "",
                    company=board,
                    location=loc or "See posting",
                    is_remote=1 if "remote" in (loc or "").lower() else 0,
                    description=job.get("content") or "",
                    url=abs_url,
                    posted_at=job.get("updated_at") or "",
                )
            )
        print(f"  Greenhouse '{board}': {len(jobs)} jobs")
    return rows


def fetch_themuse(cfg: dict) -> list[dict]:
    """The Muse public API — strong for Austin, TX location search."""
    muse = cfg.get("themuse") or {}
    if not muse.get("enabled", True):
        return []

    base = muse.get("base_url", "https://www.themuse.com/api/public/jobs")
    location = muse.get("location", "Austin, TX")
    max_pages = int(muse.get("max_pages_per_category", 2))
    rows: list[dict] = []
    seen: set[str] = set()

    for category in muse.get("categories", ["Data and Analytics"]):
        for page in range(1, max_pages + 1):
            url = (
                f"{base}?category={quote_plus(category)}"
                f"&location={quote_plus(location)}&page={page}"
            )
            try:
                data = http_get_json(url)
            except Exception as exc:  # noqa: BLE001
                print(f"  TheMuse {category} page {page} failed: {exc}")
                break

            results = data.get("results", [])
            if not results:
                break

            for job in results:
                jid = str(job.get("id", ""))
                if not jid or jid in seen:
                    continue
                seen.add(jid)
                locs = ", ".join(
                    x.get("name", "") for x in (job.get("locations") or []) if x.get("name")
                )
                company = (job.get("company") or {}).get("name") or ""
                landing = (job.get("refs") or {}).get("landing_page") or ""
                # Prefer publication HTML contents if present
                contents = job.get("contents") or ""
                rows.append(
                    normalize_row(
                        source="themuse",
                        external_id=jid,
                        title=job.get("name") or "",
                        company=company,
                        location=locs or location,
                        is_remote=1
                        if "remote" in locs.lower() or "flexible" in locs.lower()
                        else 0,
                        description=contents,
                        url=landing,
                        posted_at=str(job.get("publication_date") or ""),
                    )
                )
            print(f"  TheMuse '{category}' page {page}: {len(results)} hits")

            page_count = int(data.get("page_count") or 1)
            if page >= page_count:
                break

    return rows


def fetch_lever(cfg: dict) -> list[dict]:
    """Lever public postings API — filter to Austin when possible."""
    lever = cfg.get("lever_companies") or {}
    if not lever.get("enabled", True):
        return []

    rows: list[dict] = []
    for company in lever.get("companies", []):
        url = f"https://api.lever.co/v0/postings/{company}?mode=json"
        try:
            data = http_get_json(url)
        except Exception as exc:  # noqa: BLE001
            print(f"  Lever '{company}' skipped: {exc}")
            continue
        if not isinstance(data, list):
            print(f"  Lever '{company}': unexpected payload")
            continue

        kept = 0
        for job in data:
            cats_obj = job.get("categories") or {}
            loc = ""
            cat_bits: list[str] = []
            if isinstance(cats_obj, dict):
                loc = str(cats_obj.get("location") or "")
                for v in cats_obj.values():
                    if isinstance(v, list):
                        cat_bits.extend(str(x) for x in v)
                    elif v is not None:
                        cat_bits.append(str(v))
            text_loc = f"{loc} {' '.join(cat_bits)}".lower()
            title = job.get("text") or ""
            desc = job.get("descriptionPlain") or job.get("description") or ""
            apply_url = job.get("hostedUrl") or job.get("applyUrl") or ""
            rows.append(
                normalize_row(
                    source=f"lever:{company}",
                    external_id=str(job.get("id", "")),
                    title=title,
                    company=company,
                    location=loc or "See posting",
                    is_remote=1 if "remote" in text_loc else 0,
                    description=desc,
                    url=apply_url,
                    posted_at=str(job.get("createdAt") or ""),
                )
            )
            kept += 1
        print(f"  Lever '{company}': {kept} jobs")
    return rows


def _load_adzuna_keys(cfg: dict) -> tuple[str, str]:
    """Read Adzuna keys from env or config/adzuna_secrets.yaml."""
    import os

    app_id = os.environ.get("ADZUNA_APP_ID", "").strip()
    app_key = os.environ.get("ADZUNA_APP_KEY", "").strip()
    secrets_path = ROOT / "config" / "adzuna_secrets.yaml"
    if (not app_id or not app_key) and secrets_path.exists():
        with secrets_path.open(encoding="utf-8") as f:
            secrets = yaml.safe_load(f) or {}
        app_id = app_id or str(secrets.get("app_id", "")).strip()
        app_key = app_key or str(secrets.get("app_key", "")).strip()
    return app_id, app_key


def fetch_adzuna(cfg: dict) -> list[dict]:
    """Adzuna job search — best Austin geo filter (needs free API key)."""
    adz = cfg.get("adzuna") or {}
    if not adz.get("enabled", True):
        return []

    app_id, app_key = _load_adzuna_keys(cfg)
    if not app_id or not app_key:
        print(
            "  Adzuna skipped: no API key yet.\n"
            "  Free signup: https://developer.adzuna.com/\n"
            "  Then create config/adzuna_secrets.yaml from adzuna_secrets.example.yaml"
        )
        return []

    country = adz.get("country", "us")
    where = adz.get("where", "Austin, TX")
    rpp = int(adz.get("results_per_page", 50))
    max_pages = int(adz.get("max_pages", 2))
    rows: list[dict] = []
    seen: set[str] = set()

    for what in adz.get("what_queries", ["data analyst"]):
        for page in range(1, max_pages + 1):
            url = (
                f"https://api.adzuna.com/v1/api/jobs/{country}/search/{page}"
                f"?app_id={quote_plus(app_id)}&app_key={quote_plus(app_key)}"
                f"&results_per_page={rpp}&what={quote_plus(what)}"
                f"&where={quote_plus(where)}&content-type=application/json"
            )
            try:
                data = http_get_json(url)
            except Exception as exc:  # noqa: BLE001
                print(f"  Adzuna '{what}' page {page} failed: {exc}")
                break

            results = data.get("results", [])
            if not results:
                break

            for job in results:
                jid = str(job.get("id", ""))
                if not jid or jid in seen:
                    continue
                seen.add(jid)
                loc = (job.get("location") or {}).get("display_name") or where
                rows.append(
                    normalize_row(
                        source="adzuna",
                        external_id=jid,
                        title=job.get("title") or "",
                        company=(job.get("company") or {}).get("display_name") or "",
                        location=loc,
                        is_remote=1 if "remote" in loc.lower() else 0,
                        description=job.get("description") or "",
                        url=job.get("redirect_url") or "",
                        posted_at=str(job.get("created") or ""),
                    )
                )
            print(f"  Adzuna '{what}' page {page}: {len(results)} hits")

    return rows


def soft_filter(rows: list[dict], cfg: dict) -> list[dict]:
    """Keep analytics-ish jobs; drop obvious mismatches by title."""
    title_keep = cfg.get("keep_if_title_has_any", [])
    desc_groups = cfg.get("keep_if_description_has_all_groups", [])
    drop_words = cfg.get("drop_if_title_has_any", [])
    legacy_any = cfg.get("keep_if_title_or_description_has_any", [])
    kept: list[dict] = []

    # If title only says "Analyst", require analytics signal in title/description
    weak_title_only = {"analyst", "business analyst"}

    for row in rows:
        title = row.get("title") or ""
        desc = row.get("description") or ""
        title_l = title.lower()
        if text_has_any(title, drop_words):
            continue
        if not row.get("url"):
            continue

        title_ok = text_has_any(title, title_keep) if title_keep else False
        # tighten weak titles like bare "Analyst"
        if title_ok and any(w == title_l.strip() or w in title_l for w in weak_title_only):
            analytics_signal = [
                "data",
                "sql",
                "power bi",
                "tableau",
                "bi ",
                "business intelligence",
                "dashboard",
                "kpi",
                "manufacturing",
                "analytics",
            ]
            if not text_has_any(f"{title} {desc}", analytics_signal):
                title_ok = False

        desc_ok = False
        for group in desc_groups or []:
            if group and all(p.lower() in desc.lower() for p in group):
                desc_ok = True
                break
        legacy_ok = (
            text_has_any(f"{title} {desc}", legacy_any)
            if legacy_any and not title_keep
            else False
        )

        if title_ok or desc_ok or legacy_ok:
            kept.append(row)
        elif (row.get("source") or "").startswith("manual_seed"):
            # Always keep curated real Austin links
            kept.append(row)
    return kept


def dedupe(rows: list[dict]) -> list[dict]:
    """Prefer unique URLs; fallback to company+title."""
    out: list[dict] = []
    seen: set[str] = set()
    for row in rows:
        key = (row.get("url") or "").lower() or f"{row.get('company')}|{row.get('title')}".lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(row)
    return out


def _job_dedupe_key(df: pd.DataFrame) -> pd.Series:
    """Stable key for merge: source::external_id, else url, else company|title."""
    if "source" in df.columns and "external_id" in df.columns:
        src = df["source"].fillna("").astype(str)
        eid = df["external_id"].fillna("").astype(str)
        key = (src + "::" + eid).str.lower()
        blank = (src == "") | (eid == "")
    else:
        key = pd.Series([""] * len(df), index=df.index)
        blank = pd.Series([True] * len(df), index=df.index)

    if "url" in df.columns:
        url = df["url"].fillna("").astype(str).str.lower()
        key = key.where(~blank, url)
        blank = blank & (url == "")

    company = df["company"].fillna("").astype(str) if "company" in df.columns else ""
    title = df["title"].fillna("").astype(str) if "title" in df.columns else ""
    if not isinstance(company, pd.Series):
        company = pd.Series([company] * len(df), index=df.index)
    if not isinstance(title, pd.Series):
        title = pd.Series([title] * len(df), index=df.index)
    fallback = (company + "|" + title).str.lower()
    return key.where(~blank, fallback)


def merge_with_existing_latest(new_df: pd.DataFrame, latest_csv: Path) -> tuple[pd.DataFrame, int]:
    """
    Append newly found jobs onto existing live_jobs_latest.
    Never deletes old rows — only adds jobs with new keys.
    Returns (merged_df, newly_added_count).
    """
    cols = [
        "title",
        "company",
        "location",
        "is_remote",
        "url",
        "source",
        "posted_at",
        "description",
        "external_id",
        "collected_at",
    ]
    new_df = new_df[[c for c in cols if c in new_df.columns]].copy()
    if not latest_csv.exists():
        return new_df, len(new_df)

    old = pd.read_csv(latest_csv)
    old = old[[c for c in cols if c in old.columns]].copy()
    old["_k"] = _job_dedupe_key(old)
    new_df = new_df.copy()
    new_df["_k"] = _job_dedupe_key(new_df)

    existing = set(old["_k"].tolist())
    brand_new = new_df[~new_df["_k"].isin(existing)].copy()
    added = len(brand_new)

    merged = pd.concat([old, brand_new], ignore_index=True)
    merged = merged.drop(columns=["_k"], errors="ignore")
    # Final safety dedupe (keep first = older accumulated row)
    merged["_k"] = _job_dedupe_key(merged)
    merged = merged.drop_duplicates(subset=["_k"], keep="first").drop(columns=["_k"])
    return merged, added


def save_extract(rows: list[dict]) -> tuple[Path, Path]:
    """
    Save this run's batch as a dated snapshot (never deleted),
    then APPEND new jobs into live_jobs_latest (keep existing rows).
    """
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    df = pd.DataFrame(rows)
    if df.empty:
        df = pd.DataFrame(
            columns=[
                "source",
                "external_id",
                "title",
                "company",
                "location",
                "is_remote",
                "description",
                "url",
                "posted_at",
                "collected_at",
            ]
        )

    cols = [
        "title",
        "company",
        "location",
        "is_remote",
        "url",
        "source",
        "posted_at",
        "description",
        "external_id",
        "collected_at",
    ]
    df = df[[c for c in cols if c in df.columns]]

    # Dated snapshot of THIS fetch only (audit trail — previous dated files stay)
    csv_path = OUT_DIR / f"live_jobs_{stamp}.csv"
    xlsx_path = OUT_DIR / f"live_jobs_{stamp}.xlsx"
    df.to_csv(csv_path, index=False)
    df.to_excel(xlsx_path, index=False)

    latest_csv = OUT_DIR / "live_jobs_latest.csv"
    latest_xlsx = OUT_DIR / "live_jobs_latest.xlsx"
    merged, added = merge_with_existing_latest(df, latest_csv)
    merged.to_csv(latest_csv, index=False)
    merged.to_excel(latest_xlsx, index=False)

    print(f"Dated snapshot (this run): {csv_path.name} ({len(df)} rows)")
    print(f"Appended {added} new job(s) into latest (now {len(merged)} total)")
    return latest_csv, latest_xlsx


def main() -> None:
    print("LIVE EXTRACT starting (v2 — Austin + remote sources)...")
    cfg = load_config()

    all_rows: list[dict] = []
    print("1) The Muse (Austin, TX)...")
    all_rows.extend(fetch_themuse(cfg))
    print("2) Adzuna (Austin, TX — needs free API key)...")
    all_rows.extend(fetch_adzuna(cfg))
    print("3) Lever company boards...")
    all_rows.extend(fetch_lever(cfg))
    print("4) Greenhouse boards...")
    all_rows.extend(fetch_greenhouse(cfg))
    print("5) Remotive (remote)...")
    all_rows.extend(fetch_remotive(cfg))
    print("6) RemoteOK (remote)...")
    all_rows.extend(fetch_remoteok(cfg))
    print("7) Manual seed (curated Austin links)...")
    all_rows.extend(fetch_manual_seed())

    print(f"Raw collected: {len(all_rows)}")
    filtered = soft_filter(all_rows, cfg)
    filtered = dedupe(filtered)
    print(f"After soft filter + dedupe: {len(filtered)}")

    latest_csv, latest_xlsx = save_extract(filtered)
    print()
    print("EXTRACT complete (REAL urls).")
    print(f"  Latest CSV:  {latest_csv}")
    print(f"  Latest XLSX: {latest_xlsx}")
    print()
    print("Attribution:", cfg.get("attribution_note", ""))
    print()
    print("NEXT FOR YOU:")
    print("  1) Open notebooks/view_live.ipynb in VS Code Desktop")
    print("  2) Click a few url values — should be REAL job pages")
    print("  3) For MORE Austin volume: add free Adzuna keys (see docs/01-austin-apis.md)")


if __name__ == "__main__":
    main()
