# 00 — Overview (v2 clean rewrite)

## Problem we fixed

v1 mixed `sample_jobs` and `live_jobs` in one folder and one notebook.
That caused `example.com` practice links to appear when reviewing live data.

## v2 hard rules

1. `data/sample/` = practice only  
2. `data/live/` = real URLs only  
3. Streamlit reads **live only**  
4. Separate notebooks: `view_sample.ipynb` vs `view_live.ipynb`  
5. Page 2 = Corporate BI for **Austin onsite OR remote** (not remote-only)  
6. Page 5 = out of Greater Austin (includes Remote)

## Next build steps

1. Confirm live review in `notebooks/view_live.ipynb`  
2. TRANSFORM → write `data/processed/scored_jobs.csv` with Track A/B  
3. Point Streamlit pages at scored file  
4. SQLite load  

Old archive: `C:\Users\safiu\Desktop\Cursor\AI-Career-Intelligence-System`
