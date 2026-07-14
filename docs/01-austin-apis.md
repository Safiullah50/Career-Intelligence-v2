# 01 — More Austin TX job APIs

## Goal
Pull **more real Austin** listings (onsite + hybrid + some remote) with real apply URLs.

## Sources now in `src/extract_live.py`

| Source | Austin focus | API key? |
|--------|--------------|----------|
| **The Muse** | Yes (`location=Austin, TX`) | No |
| **Adzuna** | Yes (`where=Austin, TX`) | **Yes — free** |
| **Lever** | Company boards (filter later) | No |
| **Greenhouse** | Selected company boards | No |
| Remotive / RemoteOK | Remote-heavy | No |
| Manual seed | Curated Austin links | No |

## Get a free Adzuna key (recommended for volume)

1. Open https://developer.adzuna.com/  
2. Register / create an app  
3. Copy `app_id` and `app_key`  
4. In the project folder create:

`config/adzuna_secrets.yaml`

```yaml
app_id: "YOUR_ID_HERE"
app_key: "YOUR_KEY_HERE"
```

Or set Windows environment variables:

```powershell
$env:ADZUNA_APP_ID = "YOUR_ID_HERE"
$env:ADZUNA_APP_KEY = "YOUR_KEY_HERE"
```

5. Re-run extract (VS Code Desktop):

```powershell
cd "C:\Users\safiu\Desktop\Cursor\Career-Intelligence-v2"
python src/extract_live.py
```

## Run extract without Adzuna

Still works — Muse + Lever + Greenhouse + remote APIs + seeds.

## Review

```powershell
& "$env:LOCALAPPDATA\Programs\Microsoft VS Code\bin\code.cmd" "C:\Users\safiu\Desktop\Cursor\Career-Intelligence-v2\notebooks\view_live.ipynb"
```
