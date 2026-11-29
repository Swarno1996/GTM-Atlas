"""Rebuild catalog/ from local clones of the source repositories.

    python tools/catalog_sources.py --src /path/to/clones

Expects the clones as <owner>_<repo> folders (see SOURCES). Reads JSON only, runs nothing from them.
Writes catalog/source_workflows.csv and catalog/stats.json.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import validate_workflow  # noqa: E402

SOURCES = {
    "zie619": ("Zie619_n8n-workflows", "workflows"),
    "awesome": ("enescingoz_awesome-n8n-templates", ""),
    "josepino": ("josepino_n8n-competitor-analysis", ""),
    "vibe": ("the-vibe-marketers_local_market_research_n8n", ""),
    "kevork": ("kevorklepedjian1_N8N-GTM", ""),
}
STAGES = json.loads((ROOT / "catalog" / "stage_keywords.json").read_text())
GTM_APPS = set(json.loads((ROOT / "catalog" / "gtm_nodes.json").read_text()))


def short(t):
    return t.split(".")[-1]


def norm_name(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def rows_for(src, base):
    for p in sorted(base.rglob("*.json")):
        if ".git" in p.parts:
            continue
        try:
            wf = validate_workflow.load(p)
        except Exception:
            continue
        if not isinstance(wf, dict) or "nodes" not in wf:
            continue
        nodes = [n for n in wf["nodes"] if isinstance(n, dict)]
        types = sorted({short(n.get("type", "")) for n in nodes} - {"stickyNote"})
        notes = " ".join((n.get("parameters") or {}).get("content", "") for n in nodes if short(n.get("type", "")) == "stickyNote")
        name = wf.get("name") or p.stem
        text = f"{name} {p.stem.replace('_', ' ')} {notes[:300]}".lower()
        stages = [s for s, rx in STAGES.items() if re.search(rx, text)]
        apps = sorted(set(types) & GTM_APPS)
        lint = validate_workflow.check(wf, None)
        sig = hashlib.sha1("|".join(types).encode() + str(len(nodes)).encode()).hexdigest()[:10]
        yield {"source": src, "path": str(p.relative_to(base.parent.parent if src == "zie619" else base.parent)), "name": name,
               "nodes": len([n for n in nodes if short(n.get("type", "")) != "stickyNote"]), "gtm_nodes": " ".join(apps),
               "stages": " ".join(stages), "lint_errors": len(lint["errors"]), "first_error": (lint["errors"] or [""])[0][:120],
               "type_signature": sig, "name_key": norm_name(name)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    a = ap.parse_args()
    src_root = Path(a.src)
    rows = []
    for src, (folder, sub) in SOURCES.items():
        base = src_root / folder / sub if sub else src_root / folder
        rows.extend(rows_for(src, base))
    by_name = defaultdict(list)
    for r in rows:
        by_name[r["name_key"]].append(r)
    for r in rows:
        twins = [t for t in by_name[r["name_key"]] if t is not r]
        generic = re.fullmatch(r"[a-z0-9]+ workflow|my workflow( \d+)?|workflow \d*", r["name_key"]) is not None
        r["same_name_elsewhere"] = 0 if generic else len(twins)
        r["gtm"] = int(bool(r["stages"] or r["gtm_nodes"]))
    rows = [r for r in rows]
    out = ROOT / "catalog" / "source_workflows.csv"
    fields = ["source", "path", "name", "nodes", "gtm", "stages", "gtm_nodes", "lint_errors", "first_error", "same_name_elsewhere", "type_signature"]
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in sorted(rows, key=lambda r: (r["source"], r["path"])):
            w.writerow(r)
    stats = {}
    for src in SOURCES:
        R = [r for r in rows if r["source"] == src]
        sig = Counter(r["type_signature"] + r["name_key"] for r in R)
        stats[src] = {"workflows": len(R), "gtm_relevant": sum(r["gtm"] for r in R),
                      "pass_lint": sum(r["lint_errors"] == 0 for r in R),
                      "duplicate_files_inside_source": sum(n - 1 for n in sig.values() if n > 1)}
    a_names = {r["name_key"] for r in rows if r["source"] == "awesome"}
    z_names = {r["name_key"] for r in rows if r["source"] == "zie619"}
    stats["name_overlap_awesome_zie619"] = len(a_names & z_names)
    errs = Counter(r["first_error"].split(" ")[0] for r in rows if r["source"] == "zie619" and r["first_error"])
    stats["zie619_first_error_rules"] = dict(errs.most_common())
    (ROOT / "catalog" / "stats.json").write_text(json.dumps(stats, indent=2) + "\n")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
