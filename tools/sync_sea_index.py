"""Refresh catalog/sea_index.csv from a checkout of Atlas Workflow Sea.

    python tools/sync_sea_index.py ../Atlas-Workflow-Sea

The skill carries this compact index so an AI can find a working workflow in the Sea
before it builds one, even without network access.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://github.com/Swarno1996/Atlas-Workflow-Sea/tree/main/"
COLS = ["function", "subfunction", "title", "tool", "trigger", "apps", "ai", "checked", "url"]


def main(sea):
    rows = json.loads((Path(sea) / "index.json").read_text())
    out = ROOT / "catalog" / "sea_index.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            url = BASE + r["path"] if r.get("path") else r.get("original_url", "")
            w.writerow({**{c: r.get(c, "") for c in COLS[:-1]}, "url": url})
    print(f"wrote {out.relative_to(ROOT)}: {len(rows)} entries")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "../Atlas-Workflow-Sea")
