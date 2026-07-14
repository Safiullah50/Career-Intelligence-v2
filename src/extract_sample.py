"""
STEP: EXTRACT (learning stage)
------------------------------
What this script does:
1) Builds a list of SAMPLE job postings in Python (fake but realistic).
2) Saves them to Excel so YOU can open and review before any scoring.

We are NOT scraping LinkedIn yet.
We are NOT filtering or scoring yet.
Extract only → then you review the file.

Run:
    python src/extract_sample.py
"""

from pathlib import Path

import pandas as pd

# Project root = parent of /src
ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "sample"
OUT_XLSX = OUT_DIR / "sample_jobs.xlsx"
OUT_CSV = OUT_DIR / "sample_jobs.csv"


def build_sample_jobs() -> list[dict]:
    """
    Returns a list of job dictionaries.

    Each dict is one job posting with fields we will use later:
    - title, company, location, description, url
    - expected_track: hint for YOU while reviewing (not used by scorer yet)
      manufacturing | corporate_bi | both | reject
    """
    return [
        {
            "job_id": 1,
            "title": "Manufacturing Data Analyst",
            "company": "NXP Semiconductors",
            "location": "Austin, TX",
            "is_remote": 0,
            "description": (
                "Analyze manufacturing yield, OEE, and downtime using SQL and Power BI. "
                "Partner with process engineering on root cause analysis and KPI dashboards. "
                "Experience with MES data and scrap reduction preferred."
            ),
            "url": "https://example.com/jobs/nxp-mfg-data-analyst",
            "source": "sample",
            "expected_track": "manufacturing",
            "review_notes": "Should rank HIGH on Page 1",
        },
        {
            "job_id": 2,
            "title": "Manufacturing Systems Analyst",
            "company": "Samsung Semiconductor",
            "location": "Austin, TX",
            "is_remote": 0,
            "description": (
                "Support MES/MOM reporting, SQL investigations, and production analytics. "
                "Build dashboards for throughput, quality, and equipment performance. "
                "Collaborate with manufacturing and quality engineering teams."
            ),
            "url": "https://example.com/jobs/samsung-mfg-systems",
            "source": "sample",
            "expected_track": "manufacturing",
            "review_notes": "Tier 1 company + MES — Page 1",
        },
        {
            "job_id": 3,
            "title": "Business Intelligence Analyst",
            "company": "Dell Technologies",
            "location": "Round Rock, TX",
            "is_remote": 0,
            "description": (
                "Design Power BI dashboards and KPI reports for business stakeholders. "
                "Write SQL queries, model data, and present insights. "
                "Some exposure to manufacturing operations analytics is a plus."
            ),
            "url": "https://example.com/jobs/dell-bi-analyst",
            "source": "sample",
            "expected_track": "both",
            "review_notes": "Strong Page 2; also OK Page 1 (mfg plus)",
        },
        {
            "job_id": 4,
            "title": "Data Analyst",
            "company": "Indeed",
            "location": "Remote",
            "is_remote": 1,
            "description": (
                "Corporate data analyst role using SQL, Python, and Tableau/Power BI. "
                "Build dashboards, clean datasets, and support stakeholder reporting. "
                "No manufacturing floor experience required."
            ),
            "url": "https://example.com/jobs/indeed-data-analyst",
            "source": "sample",
            "expected_track": "corporate_bi",
            "review_notes": "Should rank HIGH on Page 2",
        },
        {
            "job_id": 5,
            "title": "BI Analyst — Reporting & Dashboards",
            "company": "Accenture",
            "location": "Austin, TX",
            "is_remote": 0,
            "description": (
                "Create Power BI reports, DAX measures, and executive KPI scorecards. "
                "Work with business users on requirements and data visualization best practices."
            ),
            "url": "https://example.com/jobs/accenture-bi",
            "source": "sample",
            "expected_track": "corporate_bi",
            "review_notes": "Page 2 corporate BI",
        },
        {
            "job_id": 6,
            "title": "Quality Data Analyst",
            "company": "Applied Materials",
            "location": "Austin, TX",
            "is_remote": 0,
            "description": (
                "Analyze defect trends, SPC, and process quality metrics with SQL and JMP/Power BI. "
                "Support root cause analysis and continuous improvement in semiconductor equipment manufacturing."
            ),
            "url": "https://example.com/jobs/amat-quality-data",
            "source": "sample",
            "expected_track": "manufacturing",
            "review_notes": "Page 1 quality analytics",
        },
        {
            "job_id": 7,
            "title": "Operations Analyst",
            "company": "Tesla",
            "location": "Austin, TX",
            "is_remote": 0,
            "description": (
                "Monitor production KPIs including throughput, scrap, and downtime. "
                "Use SQL and dashboards to support manufacturing operations decisions."
            ),
            "url": "https://example.com/jobs/tesla-ops-analyst",
            "source": "sample",
            "expected_track": "manufacturing",
            "review_notes": "Page 1 ops analytics",
        },
        {
            "job_id": 8,
            "title": "Junior Power BI Developer",
            "company": "Local Credit Union",
            "location": "Cedar Park, TX",
            "is_remote": 0,
            "description": (
                "Build and maintain Power BI reports, Power Query transforms, and basic data models. "
                "Partner with finance and operations teams on recurring KPI reporting."
            ),
            "url": "https://example.com/jobs/cu-powerbi",
            "source": "sample",
            "expected_track": "corporate_bi",
            "review_notes": "Page 2 — good BI practice role",
        },
        {
            "job_id": 9,
            "title": "MES Analyst",
            "company": "Flex",
            "location": "Austin, TX",
            "is_remote": 0,
            "description": (
                "Configure and analyze MES data, production genealogy, and shop-floor KPIs. "
                "SQL reporting and dashboard support for digital manufacturing initiatives."
            ),
            "url": "https://example.com/jobs/flex-mes",
            "source": "sample",
            "expected_track": "manufacturing",
            "review_notes": "Page 1 MES",
        },
        {
            "job_id": 10,
            "title": "Business Analyst — Analytics",
            "company": "Oracle",
            "location": "Remote",
            "is_remote": 1,
            "description": (
                "Gather requirements, write SQL, and deliver analytics reports for enterprise customers. "
                "Experience with ERP data and Power BI preferred."
            ),
            "url": "https://example.com/jobs/oracle-ba-analytics",
            "source": "sample",
            "expected_track": "corporate_bi",
            "review_notes": "Page 2; light ERP angle",
        },
        {
            "job_id": 11,
            "title": "Process Engineering Technician",
            "company": "Tesla",
            "location": "Austin, TX",
            "is_remote": 0,
            "description": (
                "Support production line troubleshooting, equipment uptime, and technician duties "
                "on battery manufacturing equipment. Shift work required."
            ),
            "url": "https://example.com/jobs/tesla-process-tech",
            "source": "sample",
            "expected_track": "reject",
            "review_notes": "REJECT — technician title (even though Austin + Tesla)",
        },
        {
            "job_id": 12,
            "title": "Equipment Maintenance Technician",
            "company": "Samsung Semiconductor",
            "location": "Austin, TX",
            "is_remote": 0,
            "description": "Perform preventive maintenance and repairs on fab equipment.",
            "url": "https://example.com/jobs/samsung-maint-tech",
            "source": "sample",
            "expected_track": "reject",
            "review_notes": "REJECT — maintenance technician",
        },
        {
            "job_id": 13,
            "title": "Data Engineer",
            "company": "Amazon",
            "location": "Seattle, WA",
            "is_remote": 0,
            "description": "Build Spark pipelines and Kafka streaming for large-scale data platforms.",
            "url": "https://example.com/jobs/amazon-de-seattle",
            "source": "sample",
            "expected_track": "reject",
            "review_notes": "REJECT — wrong location (not Austin/remote for us)",
        },
        {
            "job_id": 14,
            "title": "Field Service Engineer",
            "company": "ASML",
            "location": "Remote",
            "is_remote": 1,
            "description": "Travel to customer fabs to service lithography tools.",
            "url": "https://example.com/jobs/asml-fse",
            "source": "sample",
            "expected_track": "reject",
            "review_notes": "REJECT — field service engineer title",
        },
        {
            "job_id": 15,
            "title": "Senior Analytics Manager",
            "company": "Apple",
            "location": "Austin, TX",
            "is_remote": 0,
            "description": (
                "Lead analytics organization. Requires 10+ years experience managing teams "
                "and enterprise BI strategy."
            ),
            "url": "https://example.com/jobs/apple-senior-analytics-mgr",
            "source": "sample",
            "expected_track": "reject",
            "review_notes": "REJECT or very low — senior + 10+ years",
        },
        {
            "job_id": 16,
            "title": "Clinical Data Analyst",
            "company": "Hospital System",
            "location": "Austin, TX",
            "is_remote": 0,
            "description": "Support clinical quality reporting for physicians and nursing leadership. RN preferred.",
            "url": "https://example.com/jobs/clinical-data",
            "source": "sample",
            "expected_track": "reject",
            "review_notes": "REJECT — clinical focus",
        },
        {
            "job_id": 17,
            "title": "Digital Manufacturing Analyst",
            "company": "Siemens",
            "location": "Remote",
            "is_remote": 1,
            "description": (
                "Smart factory analytics using SQL, Python, and Power BI. "
                "OEE, throughput, and MES integration projects for industrial clients."
            ),
            "url": "https://example.com/jobs/siemens-digital-mfg",
            "source": "sample",
            "expected_track": "manufacturing",
            "review_notes": "Page 1 remote manufacturing analytics",
        },
        {
            "job_id": 18,
            "title": "Reporting Analyst",
            "company": "Whole Foods Market",
            "location": "Austin, TX",
            "is_remote": 0,
            "description": (
                "Produce recurring Excel and Power BI reports for retail operations KPIs. "
                "SQL data pulls and stakeholder communication required."
            ),
            "url": "https://example.com/jobs/wfm-reporting",
            "source": "sample",
            "expected_track": "corporate_bi",
            "review_notes": "Page 2 reporting analyst",
        },
    ]


def extract_to_excel(jobs: list[dict], xlsx_path: Path, csv_path: Path) -> None:
    """
    CONVERT list of dicts → table → Excel + CSV.

    pandas.DataFrame: turns rows of dictionaries into a spreadsheet-like table.
    to_excel / to_csv: writes that table to disk for human review.
    """
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(jobs)

    # Nice column order for Excel review
    column_order = [
        "job_id",
        "expected_track",
        "title",
        "company",
        "location",
        "is_remote",
        "description",
        "url",
        "source",
        "review_notes",
    ]
    df = df[column_order]

    df.to_excel(xlsx_path, index=False)
    df.to_csv(csv_path, index=False)

    print(f"EXTRACT complete: {len(df)} jobs written")
    print(f"  Excel: {xlsx_path}")
    print(f"  CSV:   {csv_path}")
    print()
    print("NEXT STEP FOR YOU:")
    print("  1) Open the Excel file")
    print("  2) Read expected_track and review_notes columns")
    print("  3) Tell me if rows look right (or what to change)")
    print("  4) We will NOT start Transform until you approve")


def main() -> None:
    jobs = build_sample_jobs()
    extract_to_excel(jobs, OUT_XLSX, OUT_CSV)


if __name__ == "__main__":
    main()
