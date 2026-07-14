# 02 — TRANSFORM (score live jobs)

## What TRANSFORM means

EXTRACT collected jobs into `data/live/`.  
TRANSFORM scores them and writes `data/processed/scored_jobs.csv`.

New columns include:

- `expected_track` → `manufacturing` | `corporate_bi` | `both` | `reject`
- `score_manufacturing` / `score_corporate_bi`
- `why_fit` / matched skills
- `is_austin_metro` / `is_out_of_austin` / `is_remote_like`

## Run (VS Code Desktop)

```powershell
cd "C:\Users\safiu\Desktop\Cursor\Career-Intelligence-v2"
python src/transform_score.py
```

## Review scored file

```powershell
& "$env:LOCALAPPDATA\Programs\Microsoft VS Code\bin\code.cmd" "C:\Users\safiu\Desktop\Cursor\Career-Intelligence-v2\data\processed\scored_jobs.csv"
```

Or open Streamlit (reads scored file automatically when present):

```powershell
python -m streamlit run streamlit_app/Home.py
```

## Learning map (functions in `src/transform_score.py`)

| Function | Job |
|----------|-----|
| `blob_text` | Join title+description for searching |
| `count_hits` | Count keyword matches |
| `hard_reject_reason` | Drop technician / FSE titles |
| `location_flags` | Austin vs out-of-Austin flags |
| `score_track` | Score one track (A or B) |
| `assign_track` | Pick manufacturing / BI / both / reject |
| `transform_row` | Score one job end-to-end |

## Next after TRANSFORM

LOAD → SQLite (`data/processed/career_intel.db`) when you’re ready.
