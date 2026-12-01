"""Lint n8n workflow exports against the GTM-Atlas engineering rules.

    python tools/validate_workflow.py flows/*/workflow.json
    python tools/validate_workflow.py some_export.json --json

Errors make the exit code 1. Warnings are printed but do not fail.
Standard library only; Code node syntax is checked with node when it is installed.
Every finding names the rule in modules/ it comes from (E-xx in 13-n8n-engineering.md).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TRIGGER_HINTS = ("trigger", "webhook")
TRIGGER_TYPES = {"webhook", "formTrigger", "chatTrigger", "manualTrigger", "errorTrigger", "executeWorkflowTrigger", "scheduleTrigger"}
DEPRECATED = {"cron": "use scheduleTrigger", "function": "use code", "functionItem": "use code", "start": "use manualTrigger",
              "interval": "use scheduleTrigger", "spreadsheetFile": "use extractFromFile or convertToFile"}
SECRET_PATTERNS = [
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}"), "OpenAI style key"),
    (re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}"), "Anthropic key"),
    (re.compile(r"\bxox[abposr]-[A-Za-z0-9\-]{10,}"), "Slack token"),
    (re.compile(r"\bpat-[a-z0-9]{2,4}-[0-9a-f\-]{30,}"), "HubSpot private app token"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS access key"),
    (re.compile(r"Bearer\s+[A-Za-z0-9\._\-]{24,}"), "bearer token"),
    (re.compile(r"(api[_-]?key|token|secret)=([A-Za-z0-9]{24,})", re.I), "key in a URL"),
]
BLOCKED = {"n8n-nodes-base.function", "n8n-nodes-base.functionItem", "@n8n/n8n-nodes-langchain.code"}  # n8n 2.x rejects these on import
LONG_WAIT_UNITS = {"days": 1, "weeks": 7}


def short(t: str) -> str:
    return t.split(".")[-1]


def load(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        data = data[0] if data else {}
    return data


def check(wf: dict, node_bin: str | None = None) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    setup: list[str] = []
    creds: set[str] = set()
    nodes = [n for n in wf.get("nodes", []) if isinstance(n, dict)]
    real = [n for n in nodes if short(n.get("type", "")) != "stickyNote"]
    names = [n.get("name") for n in nodes]
    if not real:
        errors.append("E-01 no nodes")
        return {"errors": errors, "warnings": warnings, "setup": setup, "credentials": []}
    if not str(wf.get("name") or "").strip():
        errors.append("E-01 the workflow has no name: n8n 2.x refuses to import it")
    if len(names) != len(set(names)):
        errors.append("E-01 duplicate node names")
    ids = [n.get("id") for n in nodes if n.get("id")]
    if len(ids) != len(set(ids)):
        errors.append("E-01 duplicate node ids")

    conn = wf.get("connections") or {}
    nameset = set(names)
    targets: dict[str, set[str]] = {}
    for src, outs in conn.items():
        if src not in nameset:
            errors.append(f"E-01 connection from unknown node '{src}'")
            continue
        for kind, branches in (outs or {}).items():
            for branch in branches or []:
                for c in branch or []:
                    t = c.get("node")
                    if t not in nameset:
                        errors.append(f"E-01 connection to unknown node '{t}'")
                    targets.setdefault(src, set()).add(t)

    by_name = {n["name"]: n for n in real}
    triggers = [n for n in real if short(n["type"]) in TRIGGER_TYPES or short(n["type"]).lower().endswith(TRIGGER_HINTS)]
    if not triggers:
        errors.append("E-02 no trigger node")
    # reachability: from triggers along main connections; ai_* sub nodes count as reached when their parent is
    reached = {n["name"] for n in triggers}
    changed = True
    while changed:
        changed = False
        for src in list(reached):
            for t in targets.get(src, ()):
                if t not in reached:
                    reached.add(t)
                    changed = True
        for src, ts in targets.items():
            if src not in reached and ts & reached and any(k.startswith("ai_") for k in (conn.get(src) or {})):
                reached.add(src)
                changed = True
    orphans = sorted(set(by_name) - reached)
    if orphans:
        errors.append(f"E-02 nodes not reachable from a trigger: {', '.join(orphans[:8])}")

    for n in real:
        t = short(n["type"])
        p = n.get("parameters") or {}
        name = n["name"]
        if n["type"] in BLOCKED:
            errors.append(f"E-03 '{name}' uses {n['type']}, which n8n 2.x refuses to import: rebuild it with a supported node (Code, or a chain with tools)")
        elif t in DEPRECATED:
            warnings.append(f"E-03 '{name}' uses deprecated node {t}: {DEPRECATED[t]}")
        if t == "noOp" and re.search(r"(model|agent|memory|chat|trigger|openai)", name, re.I):
            errors.append(f"E-03 '{name}' is a No Op standing in for a real node (broken or stripped export)")
        blob = json.dumps(p)
        for rx, label in SECRET_PATTERNS:
            if rx.search(blob):
                errors.append(f"E-04 '{name}' contains what looks like a {label}; move it into a credential")
        if n.get("credentials"):
            for ctype, c in n["credentials"].items():
                creds.add(ctype)
                if isinstance(c, dict) and c.get("id"):
                    warnings.append(f"E-04 '{name}' carries a credential id from another instance; reselect it after import")
        if t == "httpRequest":
            auth = p.get("authentication")
            if auth == "predefinedCredentialType":
                creds.add(p.get("nodeCredentialType", "?"))
            elif auth == "genericCredentialType":
                creds.add(p.get("genericAuthType", "?"))
            if not n.get("retryOnFail") and not n.get("onError") and not n.get("continueOnFail"):
                warnings.append(f"E-05 '{name}' has neither retry nor an error path")
            if "timeout" not in (p.get("options") or {}):
                warnings.append(f"E-05 '{name}' has no timeout")
        if t == "webhook":
            if (p.get("authentication") or "none") == "none":
                warnings.append(f"E-06 webhook '{name}' has no authentication; add header auth or verify a signature in code")
        if t == "wait":
            unit, amt = p.get("unit"), p.get("amount")
            if unit in LONG_WAIT_UNITS and amt:
                warnings.append(f"E-07 '{name}' waits {amt} {unit} inside one execution; keep sequence state in a table instead")
        if t == "executeWorkflow":
            v = json.dumps(p.get("workflowId"))
            if "SET_ID_OF:" in v:
                setup.append(f"set the sub-workflow id on '{name}' ({re.search(r'SET_ID_OF:([^\"]+)', v).group(1)})")
        if t in ("gmail", "slack", "googleSheets", "googleCalendar", "gmailTrigger", "lmChatOpenAi", "lmChatAnthropic", "dataTable"):
            creds.add({"gmail": "gmailOAuth2", "gmailTrigger": "gmailOAuth2", "slack": "slackApi", "googleSheets": "googleSheetsOAuth2Api",
                       "googleCalendar": "googleCalendarOAuth2Api", "lmChatOpenAi": "openAiApi", "lmChatAnthropic": "anthropicApi",
                       "dataTable": ""}[t] or "")
        if t == "dataTable":
            tbl = (p.get("dataTableId") or {}).get("value")
            if tbl:
                setup.append(f"data table '{tbl}'")
        if t == "code" and node_bin:
            src = p.get("jsCode") or ""
            wrapped = "async function __n8n($input, $, $json, $now, $today, $workflow, $execution, $getWorkflowStaticData, DateTime, helpers) {\n" + src + "\n}"
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as fh:
                fh.write(wrapped)
            r = subprocess.run([node_bin, "--check", fh.name], capture_output=True, text=True)
            Path(fh.name).unlink(missing_ok=True)
            if r.returncode != 0:
                msg = next((l for l in r.stderr.splitlines() if "Error" in l), "syntax error")
                errors.append(f"E-08 Code node '{name}' does not parse: {msg[:160]}")

    s = wf.get("settings") or {}
    if s.get("executionOrder") != "v1":
        warnings.append("E-09 settings.executionOrder is not v1")
    if not any(short(n["type"]) in ("errorTrigger", "executeWorkflowTrigger") for n in real) and not s.get("errorWorkflow"):
        setup.append("choose an error workflow in the workflow settings (GTM-00)")
    creds.discard("")
    return {"errors": errors, "warnings": warnings, "setup": sorted(set(setup)), "credentials": sorted(creds)}


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    paths = [Path(a) for a in argv if not a.startswith("--")]
    node_bin = shutil.which("node")
    report, failed = {}, 0
    for p in paths:
        try:
            r = check(load(p), node_bin)
        except Exception as exc:  # unreadable export
            r = {"errors": [f"E-00 cannot read: {exc}"], "warnings": [], "setup": [], "credentials": []}
        report[str(p)] = r
        failed += bool(r["errors"])
    if as_json:
        print(json.dumps(report, indent=2))
    else:
        for p, r in report.items():
            status = "FAIL" if r["errors"] else "ok"
            print(f"{status:4}  {p}")
            for e in r["errors"]:
                print(f"      error    {e}")
            for w in r["warnings"]:
                print(f"      warning  {w}")
        print(f"\n{len(paths) - failed} of {len(paths)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
