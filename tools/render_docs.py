"""Generate the documentation that is derived from data, so it cannot drift.

    python tools/render_docs.py          write
    python tools/render_docs.py --check  fail if a generated file is out of date

Writes flows/README.md, flows/<id>/README.md (with a Mermaid graph drawn from the
workflow's own connections) and catalog/PATTERNS.md.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_flows  # noqa: E402
import validate_workflow  # noqa: E402

SHAPES = {  # node type -> mermaid shape template
    "trigger": '{id}(["{label}"])', "decision": '{id}{{"{label}"}}', "code": '{id}[["{label}"]]',
    "table": '{id}[("{label}")]', "call": '{id}[/"{label}"/]', "ai": '{id}>"{label}"]', "default": '{id}["{label}"]',
}
CLASS = {"trigger": "trig", "decision": "dec", "code": "code", "table": "store", "call": "sub", "ai": "ai", "default": "act"}
CRED_LABEL = {"hubspotAppToken": "HubSpot private app token", "httpHeaderAuth": "Header Auth", "httpQueryAuth": "Query Auth",
              "slackApi": "Slack", "gmailOAuth2": "Gmail OAuth2", "openAiApi": "OpenAI", "perplexityApi": "Perplexity",
              "googleCalendarOAuth2Api": "Google Calendar OAuth2", "googleSheetsOAuth2Api": "Google Sheets OAuth2"}


def kind(n):
    t = n["type"].split(".")[-1]
    if t in validate_workflow.TRIGGER_TYPES or t.lower().endswith("trigger") or t == "webhook":
        return "trigger"
    if t in ("if", "switch"):
        return "decision"
    if t == "code":
        return "code"
    if t == "dataTable":
        return "table"
    if t == "executeWorkflow":
        return "call"
    if "langchain" in n["type"]:
        return "ai"
    return "default"


def mermaid(wf: dict) -> str:
    nodes = [n for n in wf["nodes"] if not n["type"].endswith("stickyNote")]
    ids = {n["name"]: f"n{i}" for i, n in enumerate(nodes)}
    lines = ["flowchart LR"]
    for n in nodes:
        k = kind(n)
        label = n["name"].replace('"', "'")
        lines.append("    " + SHAPES[k].format(id=ids[n["name"]], label=label) + f":::{CLASS[k]}")
    for src, outs in wf["connections"].items():
        for ktype, branches in outs.items():
            sw = next((n for n in nodes if n["name"] == src), None)
            for i, branch in enumerate(branches):
                for c in branch:
                    if ktype != "main":
                        lines.append(f"    {ids[src]} -.-> {ids[c['node']]}")
                        continue
                    lab = ""
                    if sw and sw["type"].endswith(".if"):
                        lab = "yes" if i == 0 else "no"
                    elif sw and sw["type"].endswith(".switch"):
                        rules = sw["parameters"]["rules"]["values"]
                        lab = rules[i]["outputKey"] if i < len(rules) else "other"
                    lines.append(f"    {ids[src]} -->{('|' + lab + '|') if lab else ''} {ids[c['node']]}")
    lines += ["    classDef trig fill:#efe5cf,stroke:#2a2018,color:#2a2018",
              "    classDef dec fill:#fff8e8,stroke:#9a2a1c,color:#2a2018",
              "    classDef code fill:#e6efe9,stroke:#2f5d50,color:#1d332c",
              "    classDef store fill:#e9e4f2,stroke:#4b3d78,color:#2a2240",
              "    classDef sub fill:#e3edf5,stroke:#2b4f6e,color:#1c3247",
              "    classDef ai fill:#f6e7e1,stroke:#9a2a1c,color:#3d1a12",
              "    classDef act fill:#ffffff,stroke:#6b5f50,color:#2a2018"]
    return "\n".join(lines)


def flow_readme(slug: str, wf: dict, purpose: str, setup: list[str]) -> str:
    rep = validate_workflow.check(wf, None)
    creds = [CRED_LABEL.get(c, c) for c in rep["credentials"]]
    tables = sorted({re.search(r"'([^']+)'", s).group(1) for s in rep["setup"] if s.startswith("data table")})
    subs = [s for s in rep["setup"] if s.startswith("set the sub-workflow")]
    meta = wf["meta"]["gtmAtlas"]
    out = [f"# {wf['name']}", "", purpose, "", "```mermaid", mermaid(wf), "```", "",
           "Shapes: rounded = trigger, diamond = decision, double box = Code (tested in `tests/test_code_nodes.py`), cylinder = data table, parallelogram = sub-workflow call, flag = model step.", "",
           "## Setup", ""]
    out += [f"{i}. {s}" for i, s in enumerate(setup, 1)]
    out += ["", "## Needs", "", f"- Credentials: {', '.join(creds) if creds else 'none'}",
            f"- Data tables: {', '.join(tables) if tables else 'none'} (schemas in [DATA_TABLES.md](../DATA_TABLES.md))"]
    if subs:
        out.append(f"- Sub-workflows: {'; '.join(s.replace('set the sub-workflow id on ', '') for s in subs)}. Import and publish those first, then pick them on the Execute Workflow node.")
    out += [f"- Patterns: {', '.join(t for t in meta['tags'] if t.startswith('P'))} in [PATTERNS.md](../../catalog/PATTERNS.md)", "",
            "Import: n8n, Workflows, Import from file, choose `workflow.json` in this folder.", ""]
    return "\n".join(out)


def flows_index(items) -> str:
    out = ["# Flows", "", "Fourteen importable n8n workflows. Build them with `python tools/build_flows.py`; never edit `workflow.json` by hand.", "",
           "## Import order", "",
           "1. Create the data tables in [DATA_TABLES.md](DATA_TABLES.md).",
           "2. Import and publish GTM-00 Error alerts; choose it as the error workflow in every other flow.",
           "3. Import and publish the sub-workflows GTM-02, GTM-03 and GTM-04 (n8n 2.x calls only published sub-workflows).",
           "4. Import the rest, set Config values and credentials, then pick the sub-workflow ids on the Execute Workflow nodes.",
           "5. Run each flow once by hand with test data before you activate it.", "",
           "| Flow | What it does | Trigger |", "|---|---|---|"]
    for slug, wf, purpose, _ in items:
        trig = next(n["type"].split(".")[-1] for n in wf["nodes"] if kind(n) == "trigger")
        out.append(f"| [{wf['name']}]({slug}/README.md) | {purpose.split('. ')[0].rstrip('.')}. | {trig} |")
    out += ["", "## How they connect", "", "```mermaid", """flowchart LR
    S12(["GTM-12 hiring signals"]) -->|signals| T[("gtm_signals")]
    T --> S02[/"GTM-02 score"/]
    S05(["GTM-05 inbound"]) --> S04[/"GTM-04 CRM guard"/]
    S03[/"GTM-03 enrich"/] --> S04
    S02 --> S03
    S05 -->|cold| Q[("gtm_sequence_state")]
    Q --> S06(["GTM-06 sequences"])
    S06 --> M{{"mailbox"}}
    M --> S07(["GTM-07 reply triage"])
    S07 -->|status| Q
    S07 -->|unsubscribe| X[("gtm_suppression")]
    X --> S04
    X --> S06
    S08(["GTM-08 call outcomes"]) --> X
    S09(["GTM-09 champions"]) --> CRM[("HubSpot")]
    S04 --> CRM
    S08 --> CRM
    S10(["GTM-10 meeting prep"]) --> CRM
    S11(["GTM-11 digest"]) --> CRM
    S01(["GTM-01 competitors"])
    E(["GTM-00 errors + 00b watchdog"]) -.-> S06""", "```", "",
            "Sub-workflows (parallelogram) are the single owners of scoring, enrichment and CRM writes. Tables (cylinder) carry state between flows.", ""]
    return "\n".join(out)


def patterns_md() -> str:
    d = json.loads((ROOT / "catalog" / "patterns.json").read_text())
    out = ["# Pattern registry", "", d["_about"], "",
           "| ID | Stage | Job | Atlas flow | Owner module | Best references |", "|---|---|---|---|---|---|"]
    for p in d["patterns"]:
        best = "<br>".join(f"`{b[0].split('/', 1)[0]}` {Path(b[0]).stem[:60]}: {b[1]}" for b in p["best"]) or p.get("note", "")
        out.append(f"| {p['id']} | {p['stage']} | {p['name']} | {p['flow'] or 'planned'} | [{p['module']}](../modules/{p['module']}.md) | {best} |")
    out += ["", "## Overlapping versions", "", "These cover the same job as a reference above and add nothing the Atlas needs.", ""]
    for p in d["patterns"]:
        if p["also"]:
            out.append(f"- **{p['id']} {p['name']}**: " + "; ".join(f"`{a}`" for a in p["also"]))
    return "\n".join(out) + "\n"


def main() -> int:
    check = "--check" in sys.argv
    built = build_flows.build()
    meta = {}
    for b in build_flows.BUILDERS:
        f = b()
        meta[f.fid] = (f.purpose, f.setup)
    files = {}
    items = []
    for slug, wf in built.items():
        purpose, setup = meta[wf["meta"]["gtmAtlas"]["id"]]
        files[ROOT / "flows" / slug / "README.md"] = flow_readme(slug, wf, purpose, setup)
        items.append((slug, wf, purpose, setup))
    files[ROOT / "flows" / "README.md"] = flows_index(items)
    files[ROOT / "catalog" / "PATTERNS.md"] = patterns_md()
    bad = 0
    for path, text in files.items():
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                print(f"out of date: {path.relative_to(ROOT)}")
                bad += 1
        else:
            path.write_text(text, encoding="utf-8")
    if not check:
        print(f"wrote {len(files)} files")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
