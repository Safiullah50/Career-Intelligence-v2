import json
from pathlib import Path

ROOT = Path(r"C:\Users\safiu\Desktop\Cursor\Career-Intelligence-v2")


def make_nb(title: str, csv_path: str, mode: str) -> dict:
    cells = []
    cells.append(
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                f"# {title}\n",
                "\n",
                f"**Mode:** `{mode}` only — sample and live are in different folders in v2.\n",
                "\n",
                "VS Code Desktop: Select Python kernel → Run all with Shift+Enter.\n",
            ],
        }
    )
    cells.append(
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "import pandas as pd\n",
                "from pathlib import Path\n",
                "import webbrowser\n",
                "\n",
                f'csv_path = Path(r"{csv_path}")\n',
                'print("File:", csv_path)\n',
                'print("Exists:", csv_path.exists())\n',
                "df = pd.read_csv(csv_path)\n",
                'print("Rows:", len(df))\n',
                "df\n",
            ],
        }
    )
    cells.append(
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "cols = [c for c in [\"title\", \"company\", \"location\", \"url\", \"source\", \"expected_track\"] if c in df.columns]\n",
                "df[cols]\n",
            ],
        }
    )
    if mode == "live":
        cells.append(
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    'company_name = "Sustainment"  # try CesiumAstro, Saronic\n',
                    'hits = df[df["company"].astype(str).str.contains(company_name, case=False, na=False)]\n',
                    "if len(hits):\n",
                    '    print(hits.iloc[0]["title"], hits.iloc[0]["url"])\n',
                    '    webbrowser.open(hits.iloc[0]["url"])\n',
                    "else:\n",
                    '    print("No match. Companies:", sorted(df["company"].astype(str).unique()))\n',
                ],
            }
        )
    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python"},
        },
        "cells": cells,
    }


live = make_nb(
    "View LIVE Jobs",
    str(ROOT / "data" / "live" / "live_jobs_latest.csv"),
    "live",
)
sample = make_nb(
    "View SAMPLE Jobs (practice)",
    str(ROOT / "data" / "sample" / "sample_jobs.csv"),
    "sample",
)

(ROOT / "notebooks" / "view_live.ipynb").write_text(
    json.dumps(live, indent=1), encoding="utf-8"
)
(ROOT / "notebooks" / "view_sample.ipynb").write_text(
    json.dumps(sample, indent=1), encoding="utf-8"
)
print("notebooks written")
