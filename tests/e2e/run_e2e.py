"""End to end: import the flows into a real n8n, point them at a local mock of the vendor APIs, run them.

    N8N_BIN=/path/to/node_modules/.bin/n8n python tests/e2e/run_e2e.py

Needs a local n8n (npm install n8n) and the Node version it asks for. Not part of the default
pytest run because it takes about a minute and installs nothing by itself.
Covers the sub-workflow chain that every outbound and inbound flow depends on:
GTM-02 scoring, GTM-03 enrichment waterfall, GTM-04 CRM guard.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import build_flows  # noqa: E402

PORT = 18080
MOCK = f"http://127.0.0.1:{PORT}"
CALLS: list[tuple[str, str, dict]] = []

PEOPLE = {  # who each provider knows
    "hunter": {"lena.hartmann@hansa.example"},
    "prospeo": {"tobias.kern@hansa.example"},
}
NB_RESULT = {"lena.hartmann@hansa.example": "valid", "tobias.kern@hansa.example": "valid", "dirk@westfalen.example": "invalid"}
HUBSPOT = {"companies": {"alpen.example": {"id": "200", "properties": {"name": "Alpenwerk", "domain": "alpen.example", "lifecyclestage": "customer"}}},
           "contacts": {}}


class Mock(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        CALLS.append(("GET", u.path, q))
        if u.path == "/hunter/v2/email-finder":
            email = f"{q.get('first_name', '').lower()}.{q.get('last_name', '').lower()}@{q.get('domain')}"
            return self._send(200, {"data": {"email": email, "score": 91}}) if email in PEOPLE["hunter"] else self._send(404, {"errors": [{"details": "not found"}]})
        if u.path == "/lusha/v2/person":
            if q.get("lastName") == "Schulte":
                return self._send(200, {"contact": {"data": {"emailAddresses": [{"address": "dirk@westfalen.example", "type": "work"}], "phoneNumbers": [{"number": "+49 231 555 0101", "doNotCall": False}]}}})
            return self._send(404, {"message": "not found"})
        if u.path == "/greenhouse/v1/boards/acme/jobs":
            return self._send(200, {"jobs": [{"id": 11, "title": "Account Executive DACH", "location": {"name": "Berlin"}, "absolute_url": "https://jobs/11"},
                                             {"id": 12, "title": "Data Engineer", "location": {"name": "Berlin"}, "absolute_url": "https://jobs/12"}]})
        if u.path == "/lever/v0/postings/beta":
            return self._send(200, [{"id": "b1", "text": "Head of Revenue Operations", "categories": {"location": "Munich"}, "hostedUrl": "https://jobs/b1", "createdAt": 1764000000000}])
        if u.path == "/neverbounce/v4/single/check":
            return self._send(200, {"status": "success", "result": NB_RESULT.get(q.get("email"), "unknown")})
        return self._send(404, {"error": "no route"})

    def do_POST(self):
        u = urlparse(self.path)
        b = self._body()
        CALLS.append(("POST", u.path, b))
        if u.path == "/prospeo/enrich-person":
            d = b.get("data", {})
            email = f"{d.get('first_name', '').lower()}.{d.get('last_name', '').lower()}@{d.get('company_website')}"
            return self._send(200, {"error": False, "person": {"email": {"email": email, "status": "VERIFIED", "revealed": True}}}) if email in PEOPLE["prospeo"] else self._send(400, {"error": True, "error_code": "NO_MATCH"})
        if u.path.endswith("/companies/search"):
            v = b["filterGroups"][0]["filters"][0]["value"]
            hit = HUBSPOT["companies"].get(v)
            return self._send(200, {"total": int(bool(hit)), "results": [hit] if hit else []})
        if u.path.endswith("/contacts/search"):
            v = b["filterGroups"][0]["filters"][0]["value"]
            hit = HUBSPOT["contacts"].get(v)
            return self._send(200, {"total": int(bool(hit)), "results": [hit] if hit else []})
        if u.path == "/hubspot/crm/v3/objects/companies":
            cid = str(300 + len(HUBSPOT["companies"]))
            HUBSPOT["companies"][b["properties"]["domain"]] = {"id": cid, "properties": b["properties"]}
            return self._send(201, {"id": cid, "properties": b["properties"]})
        if u.path == "/hubspot/crm/v3/objects/contacts/batch/upsert":
            inp = b["inputs"][0]
            existing = HUBSPOT["contacts"].get(inp["id"])
            cid = existing["id"] if existing else str(900 + len(HUBSPOT["contacts"]))
            HUBSPOT["contacts"][inp["id"]] = {"id": cid, "properties": inp["properties"]}
            return self._send(200, {"status": "COMPLETE", "results": [{"id": cid, "new": not existing, "properties": inp["properties"]}]})
        if u.path in ("/hubspot/crm/v3/objects/notes", "/hubspot/crm/v3/objects/tasks"):
            return self._send(201, {"id": "n" + str(len(CALLS))})
        return self._send(404, {"error": "no route"})

    def do_PATCH(self):
        u = urlparse(self.path)
        CALLS.append(("PATCH", u.path, self._body()))
        return self._send(200, {"id": u.path.rsplit("/", 1)[-1]})

    def do_PUT(self):
        u = urlparse(self.path)
        CALLS.append(("PUT", u.path, {}))
        return self._send(200, {"status": "COMPLETE"})


REWRITE = {"https://api.hunter.io": f"{MOCK}/hunter", "https://api.prospeo.io": f"{MOCK}/prospeo",
           "https://api.lusha.com": f"{MOCK}/lusha", "https://api.neverbounce.com": f"{MOCK}/neverbounce",
           "https://api.hubapi.com": f"{MOCK}/hubspot", "https://boards-api.greenhouse.io": f"{MOCK}/greenhouse",
           "https://api.lever.co": f"{MOCK}/lever"}
CREDS = [
    {"id": "e2eQuery00000001", "name": "Mock query auth", "type": "httpQueryAuth", "data": {"name": "api_key", "value": "test"}},
    {"id": "e2eHeader0000001", "name": "Mock header auth", "type": "httpHeaderAuth", "data": {"name": "X-KEY", "value": "test"}},
    {"id": "e2eHubspot000001", "name": "Mock HubSpot", "type": "hubspotAppToken", "data": {"appToken": "pat-test"}},
]
CRED_FOR = {"httpQueryAuth": CREDS[0], "httpHeaderAuth": CREDS[1], "hubspotAppToken": CREDS[2]}
IDS = {"gtm-02-score-accounts": "e2eGtm02Scoring1", "gtm-03-enrichment-waterfall": "e2eGtm03Waterfal", "gtm-04-crm-guard-hubspot": "e2eGtm04CrmGuard",
       "gtm-08-call-outcome-write-back": "e2eGtm08CallsOut", "gtm-12-hiring-signal-watch": "e2eGtm12Hiring01"}
SUBFLOWS = ("gtm-02-score-accounts", "gtm-03-enrichment-waterfall", "gtm-04-crm-guard-hubspot")
FIXTURES = {
    "gtm-12-hiring-signal-watch": {"Get watched accounts": [{"domain": "acme.example", "name": "Acme", "ats": "greenhouse", "board_token": "acme"},
                                                            {"domain": "beta.example", "name": "Beta", "ats": "lever", "board_token": "beta"}]},
    "gtm-08-call-outcome-write-back": {"Dialer webhook": [{"body": {"$status": "sperre", "crm_contact_id": "901", "$call_id": "call-1", "agent": "Mia"}}]},
}
SILENT = ("slack", "gmail", "respondToWebhook")  # replaced by No Op: nothing leaves the machine


def make_copy(slug, wf):
    s = json.dumps(wf)
    for a, b in REWRITE.items():
        s = s.replace(a, b)
    wf = json.loads(s)
    extra_start = []
    for n in wf["nodes"]:
        p = n["parameters"]
        kind = p.get("nodeCredentialType") or p.get("genericAuthType")
        if kind in CRED_FOR:
            c = CRED_FOR[kind]
            n["credentials"] = {kind: {"id": c["id"], "name": c["name"]}}
        fx = FIXTURES.get(slug, {})
        if n["name"] in fx:  # trigger or data source replaced by fixed items
            items = json.dumps([{"json": i} for i in fx[n["name"]]])
            if n["type"].endswith(("Trigger", "webhook")):  # keep the name, start it from a manual trigger
                extra_start.append(n["name"])
            n.update({"type": "n8n-nodes-base.code", "typeVersion": 2, "parameters": {"jsCode": f"return {items};"}})
        elif n["type"].endswith("dataTable"):  # no data tables in a CLI-only instance: replace with an empty pass-through
            n.update({"type": "n8n-nodes-base.code", "typeVersion": 2, "parameters": {"jsCode": "return [{ json: {} }];"}})
            n.pop("alwaysOutputData", None)
        elif n["type"].endswith("scheduleTrigger"):
            n.update({"type": "n8n-nodes-base.manualTrigger", "typeVersion": 1, "parameters": {}})
        elif n["type"].split(".")[-1] in SILENT:
            n.update({"type": "n8n-nodes-base.noOp", "typeVersion": 1, "parameters": {}})
    for name in extra_start:
        wf["nodes"].append({"id": "e2e-start", "name": "E2E run", "type": "n8n-nodes-base.manualTrigger", "typeVersion": 1, "position": [-260, 0], "parameters": {}})
        wf["connections"]["E2E run"] = {"main": [[{"node": name, "type": "main", "index": 0}]]}
    wf["id"] = IDS[slug]
    wf["active"] = slug in SUBFLOWS
    return wf


def harness(hid, name, target, items):
    return {"id": hid, "name": name, "active": False, "settings": {"executionOrder": "v1"}, "connections": {
        "Run": {"main": [[{"node": "Fixtures", "type": "main", "index": 0}]]},
        "Fixtures": {"main": [[{"node": "Call", "type": "main", "index": 0}]]}},
        "nodes": [
            {"id": "h1", "name": "Run", "type": "n8n-nodes-base.manualTrigger", "typeVersion": 1, "position": [0, 0], "parameters": {}},
            {"id": "h2", "name": "Fixtures", "type": "n8n-nodes-base.code", "typeVersion": 2, "position": [200, 0],
             "parameters": {"jsCode": f"return {json.dumps([{'json': i} for i in items])};"}},
            {"id": "h3", "name": "Call", "type": "n8n-nodes-base.executeWorkflow", "typeVersion": 1.1, "position": [400, 0],
             "parameters": {"mode": "each", "workflowId": {"__rl": True, "mode": "id", "value": target}, "options": {"waitForSubWorkflow": True}}}]}


def run(cmd, env):
    r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)}\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    return r.stdout + "\n" + r.stderr


def node_output(stdout, node):
    marker = "=" * 36
    data, _ = json.JSONDecoder().raw_decode(stdout.split(marker, 1)[1].lstrip())
    rd = data.get("data", data).get("resultData", {}).get("runData", {})
    return [i["json"] for run in rd.get(node, []) for i in (run["data"]["main"][0] or [])]


def last_output(stdout):
    marker = "=" * 36
    if marker not in stdout:
        raise RuntimeError(stdout[-2000:])
    data, _ = json.JSONDecoder().raw_decode(stdout.split(marker, 1)[1].lstrip())
    rd = data.get("data", data).get("resultData", {}).get("runData", {})
    return [i["json"] for i in rd["Call"][-1]["data"]["main"][0]]


def main() -> int:
    n8n = os.environ.get("N8N_BIN") or shutil.which("n8n")
    if not n8n:
        print("set N8N_BIN to a local n8n binary")
        return 2
    keep = os.environ.get("E2E_HOME")
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Mock)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    home = keep or tempfile.mkdtemp(prefix="gtm-atlas-e2e-")
    shutil.rmtree(home, ignore_errors=True)
    os.makedirs(home)
    env = dict(os.environ, N8N_USER_FOLDER=home, N8N_DIAGNOSTICS_ENABLED="false", N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS="false",
               N8N_USE_WORKFLOW_PUBLICATION_SERVICE="false", N8N_BLOCK_ENV_ACCESS_IN_NODE="false")
    built = build_flows.build()
    wdir = Path(home) / "wf"
    wdir.mkdir()
    for slug in IDS:
        (wdir / f"{slug}.json").write_text(json.dumps(make_copy(slug, built[slug])))
    people = [{"first_name": "Lena", "last_name": "Hartmann", "domain": "hansa.example", "need_phone": False},
              {"first_name": "Tobias", "last_name": "Kern", "domain": "hansa.example", "need_phone": False},
              {"first_name": "Dirk", "last_name": "Schulte", "domain": "westfalen.example", "need_phone": True},
              {"first_name": "Nobody", "last_name": "Known", "domain": "void.example", "need_phone": False}]
    accounts = [{"domain": "a.example", "industry": "logistics", "employees": 1500, "country": "DE",
                 "signals": [{"type": "new_sales_leader", "date": "2026-11-25"}]},
                {"domain": "b.example", "industry": "retail", "employees": 50, "country": "DE", "signals": []}]
    crm = [{"mode": "outbound", "company": {"name": "Hansa", "domain": "https://www.hansa.example"}, "contact": {"email": "lena.hartmann@hansa.example", "first_name": "Lena"}},
           {"mode": "outbound", "company": {"name": "Hansa", "domain": "hansa.example"}, "contact": {"email": "lena.hartmann@hansa.example", "first_name": "Lena", "title": "COO"}},
           {"mode": "outbound", "company": {"name": "Alpenwerk", "domain": "alpen.example"}, "contact": {"email": "x@alpen.example"}},
           {"mode": "inbound", "company": {"name": "Alpenwerk", "domain": "alpen.example"}, "contact": {"email": "y@alpen.example"}}]
    (wdir / "h02.json").write_text(json.dumps(harness("e2eHarness000002", "e2e 02", IDS["gtm-02-score-accounts"], accounts)))
    (wdir / "h03.json").write_text(json.dumps(harness("e2eHarness000003", "e2e 03", IDS["gtm-03-enrichment-waterfall"], people)))
    (wdir / "h04.json").write_text(json.dumps(harness("e2eHarness000004", "e2e 04", IDS["gtm-04-crm-guard-hubspot"], crm)))
    cfile = Path(home) / "creds.json"
    cfile.write_text(json.dumps(CREDS))
    run([n8n, "import:credentials", f"--input={cfile}"], env)
    run([n8n, "import:workflow", "--separate", f"--input={wdir}"], env)
    for wid in (IDS[k] for k in SUBFLOWS):  # n8n 2.x only calls published sub-workflows
        print(run([n8n, "publish:workflow", f"--id={wid}"], env)[-300:])

    failures = []

    def expect(cond, msg):
        print(("PASS  " if cond else "FAIL  ") + msg)
        if not cond:
            failures.append(msg)

    out = last_output(run([n8n, "execute", "--id=e2eHarness000002", ], env))
    tiers = {o["domain"]: o["tier"] for o in out}
    expect(tiers == {"a.example": "A", "b.example": "X"}, f"GTM-02 tiers {tiers}")

    out = last_output(run([n8n, "execute", "--id=e2eHarness000003", ], env))
    by = {o["last_name"]: o for o in out}
    expect(by["Hartmann"]["email_source"] == "hunter" and by["Hartmann"]["email"], "GTM-03 Hunter wins for Hartmann")
    expect(by["Kern"]["email_source"] == "prospeo" and len(by["Kern"]["attempts"]) == 2, "GTM-03 falls through to Prospeo for Kern")
    expect(by["Schulte"]["email"] is None and by["Schulte"]["phone"] == "+492315550101", "GTM-03 Schulte: invalid email dropped, phone kept")
    expect(by["Known"]["outcome"] == "not_found" and by["Known"]["email"] is None, "GTM-03 unknown person: nothing invented")

    out = last_output(run([n8n, "execute", "--id=e2eHarness000004", ], env))
    expect(out[0]["action"] == "write" and out[0]["contact_created"] is True and out[0]["company_id"], "GTM-04 creates company and contact")
    expect(out[1]["action"] == "write" and out[1]["contact_created"] is False and out[1]["company_id"] == out[0]["company_id"], "GTM-04 second run updates, no duplicate")
    expect(out[2]["action"] == "skip" and out[2]["reason"] == "customer_or_open_deal", "GTM-04 outbound skips a customer")
    expect(out[3]["action"] == "write", "GTM-04 inbound still writes for a customer")
    creates = [c for c in CALLS if c[0] == "POST" and c[1] == "/hubspot/crm/v3/objects/companies"]
    expect(len(creates) == 1, f"GTM-04 exactly one company created ({len(creates)})")
    stdout = run([n8n, "execute", f"--id={IDS['gtm-12-hiring-signal-watch']}"], env)
    jobs = node_output(stdout, "Only new jobs")
    expect(sorted(j["dedupe_key"] for j in jobs) == ["greenhouse:acme:11", "lever:beta:b1"], f"GTM-12 matched persona jobs on two boards ({len(jobs)})")
    again = node_output(run([n8n, "execute", f"--id={IDS['gtm-12-hiring-signal-watch']}"], env), "Only new jobs")
    expect(again == [], f"GTM-12 second run reports nothing new ({len(again)})")

    before = len(CALLS)
    stdout = run([n8n, "execute", f"--id={IDS['gtm-08-call-outcome-write-back']}"], env)
    writes = CALLS[before:]
    expect([w[0] for w in writes] == ["POST", "PATCH"] and writes[1][2]["properties"]["phone"] == "", f"GTM-08 do_not_call: note plus phone cleared {[w[:2] for w in writes]}")
    expect(node_output(stdout, "Suppress contact") != [], "GTM-08 do_not_call reaches the suppression step")
    srv.shutdown()
    print(f"\n{'all passed' if not failures else str(len(failures)) + ' failed'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
