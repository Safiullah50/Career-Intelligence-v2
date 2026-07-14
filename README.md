# Career Intelligence v2 (Clean Rewrite)

Personal job monitor for **Safi Ullah** — Manufacturing Analytics + Corporate BI.

## Why a new folder?

The first project (`AI-Career-Intelligence-System`) mixed **sample** and **live** files in one `data/raw` folder. That caused notebooks/Streamlit to show `example.com` practice jobs when we meant real links.

**v2 rule: sample and live never share a folder.**

| Folder | Contents | Use for |
|--------|----------|---------|
| `data/sample/` | Practice jobs (`example.com`) | Learning filters / demos |
| `data/live/` | Real API + seed jobs (real URLs) | Daily review + Streamlit |
| `data/processed/` | Scored output (TRANSFORM later) | Pages after scoring |

Old project (keep as archive/reference):  
`C:\Users\safiu\Desktop\Cursor\AI-Career-Intelligence-System`

---

## Career goal

Technician → **Manufacturing Data / Systems Analyst** (primary)  
and **Corporate BI / Data Analyst** (secondary: Austin onsite **or** remote)

## Streamlit pages

1. Manufacturing matches  
2. Corporate BI matches (**Austin onsite + remote**, not remote-only)  
3. Summary / rejects  
4. Responsibility fit  
5. Out of Austin (includes Remote)

## Learning order

1. EXTRACT sample (optional practice) → `data/sample/`  
2. EXTRACT live → `data/live/` + review `notebooks/view_live.ipynb`  
3. **TRANSFORM** → `data/processed/scored_jobs.csv` (`python src/transform_score.py`)  
4. LOAD SQL (next)  
5. Streamlit (reads scored file automatically)

Docs: [docs/02-transform.md](docs/02-transform.md)

## Quick start (VS Code Desktop)

```powershell
cd "C:\Users\safiu\Desktop\Cursor\Career-Intelligence-v2"
```

Review live jobs notebook:

```powershell
& "$env:LOCALAPPDATA\Programs\Microsoft VS Code\bin\code.cmd" "C:\Users\safiu\Desktop\Cursor\Career-Intelligence-v2\notebooks\view_live.ipynb"
```

Run live extract:

```powershell
python src/extract_live.py
```

For **more Austin volume**, add a free Adzuna API key — see [docs/01-austin-apis.md](docs/01-austin-apis.md).

Run Streamlit (**reads `data/live` only**):

```powershell
python -m streamlit run streamlit_app/Home.py
```

Do **not** use plain `code` — it opens Cursor on your PC. Use `code.cmd` as above.
