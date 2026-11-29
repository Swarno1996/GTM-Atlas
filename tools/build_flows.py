"""Build every GTM-Atlas n8n workflow from one source of truth.

    python tools/build_flows.py          write flows/<id>/workflow.json
    python tools/build_flows.py --check  fail if a committed file differs from the build

Code node logic lives in flows/code/*.js so it can be tested outside n8n
(tests/test_code_nodes.py). This script inlines it, assigns stable ids and
positions, and writes the connections, so a flow never drifts from its tests.
"""
from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE = ROOT / "flows" / "code"
NS = uuid.UUID("3b7c2f1e-9d4a-4e8b-b1c2-6a5f0e7d9c31")
TZ = "Europe/Berlin"


def js(name: str, **subs: str) -> tuple[str, str]:
    src = (CODE / f"{name}.js").read_text(encoding="utf-8")
    for k, v in subs.items():
        src = src.replace(f"__{k}__", v)
    mode = "runOnceForEachItem" if src.startswith("// mode: each") else "runOnceForAllItems"
    return src, mode


class Flow:
    def __init__(self, fid: str, name: str, purpose: str, setup: list[str], tags: list[str]):
        self.fid, self.name, self.purpose, self.setup, self.tags = fid, name, purpose, setup, tags
        self.nodes: list[dict] = []
        self.conn: dict[str, dict[str, list[list[dict]]]] = {}

    def _id(self, key: str) -> str:
        return str(uuid.uuid5(NS, f"{self.fid}/{key}"))

    def add(self, name, type_, version, params, col, row, pkg="n8n-nodes-base", **extra):
        n = {"parameters": params, "id": self._id(name), "name": name, "type": f"{pkg}.{type_}",
             "typeVersion": version, "position": [col * 260, row * 200]}
        n.update(extra)
        self.nodes.append(n)
        return name

    def link(self, a, b, out=0, kind="main", inp=0):
        outs = self.conn.setdefault(a, {}).setdefault(kind, [])
        while len(outs) <= out:
            outs.append([])
        outs[out].append({"node": b, "type": kind, "index": inp})

    def chain(self, *names):
        for a, b in zip(names, names[1:]):
            self.link(a, b)

    # ---- node helpers -------------------------------------------------------
    def config(self, values: dict, col=1, row=0):
        assigns = []
        for k, v in values.items():
            t = "number" if isinstance(v, (int, float)) and not isinstance(v, bool) else "string"
            assigns.append({"id": self._id(f"cfg/{k}"), "name": k, "value": v if t == "number" else str(v), "type": t})
        return self.add("Config", "set", 3.4, {"assignments": {"assignments": assigns}, "options": {}}, col, row)

    def code(self, name, file, col, row, **subs):
        src, mode = js(file, **subs)
        p = {"jsCode": src}
        if mode == "runOnceForEachItem":
            p["mode"] = mode
        return self.add(name, "code", 2, p, col, row)

    def http(self, name, method, url, col, row, auth=None, body=None, query=None, headers=None,
             on_error=None, batch=None, timeout=30000, full=False):
        p: dict = {"method": method, "url": url}
        if auth:
            kind, cred = auth
            if kind == "predefined":
                p.update({"authentication": "predefinedCredentialType", "nodeCredentialType": cred})
            else:
                p.update({"authentication": "genericCredentialType", "genericAuthType": cred})
        if query:
            p.update({"sendQuery": True, "queryParameters": {"parameters": [{"name": k, "value": v} for k, v in query.items()]}})
        if headers:
            p.update({"sendHeaders": True, "headerParameters": {"parameters": [{"name": k, "value": v} for k, v in headers.items()]}})
        if body is not None:
            p.update({"sendBody": True, "specifyBody": "json", "jsonBody": body})
        opts: dict = {"timeout": timeout}
        if batch:
            opts["batching"] = {"batch": {"batchSize": batch[0], "batchInterval": batch[1]}}
        if full:
            opts["response"] = {"response": {"fullResponse": True, "neverError": True}}
        p["options"] = opts
        extra = {}
        if on_error:
            extra["onError"] = on_error
            extra["alwaysOutputData"] = True
        else:
            extra.update({"retryOnFail": True, "maxTries": 3, "waitBetweenTries": 2000})
        return self.add(name, "httpRequest", 4.2, p, col, row, **extra)

    def hubspot(self, name, method, path, col, row, body=None, on_error=None):
        return self.http(name, method, f"https://api.hubapi.com{path}", col, row,
                         auth=("predefined", "hubspotAppToken"), body=body, on_error=on_error)

    def cond(self, name, left, op, col, row, right="", typ="boolean"):
        c = {"id": self._id(f"{name}/c"), "leftValue": left, "rightValue": right,
             "operator": {"type": typ, "operation": op, **({"singleValue": True} if op in ("true", "false", "notEmpty", "empty", "exists") else {})}}
        return self.add(name, "if", 2.2, {"conditions": {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose", "version": 2},
                                                          "conditions": [c], "combinator": "and"}, "options": {}}, col, row)

    def switch(self, name, field, keys, col, row, fallback=True):
        rules = [{"outputKey": k, "renameOutput": True, "conditions": {
            "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict", "version": 2},
            "combinator": "and",
            "conditions": [{"id": self._id(f"{name}/{k}"), "leftValue": f"={{{{ $json.{field} }}}}", "rightValue": k,
                            "operator": {"type": "string", "operation": "equals"}}]}} for k in keys]
        opts = {"fallbackOutput": "extra", "renameFallbackOutput": "other"} if fallback else {}
        return self.add(name, "switch", 3.2, {"rules": {"values": rules}, "options": opts}, col, row)

    def table(self, name, op, table, col, row, filters=None, values=None, auto=False, match="allConditions", return_all=True, **extra):
        p: dict = {"dataTableId": {"__rl": True, "mode": "name", "value": table}}
        if op != "insert":
            p["operation"] = op
        if filters:
            p["matchType"] = match
            p["filters"] = {"conditions": [{"keyName": k, "condition": c, "keyValue": v} for k, c, v in filters]}
        if op == "get":
            p["returnAll"] = return_all
        if op in ("insert", "update", "upsert"):
            p["columns"] = {"mappingMode": "autoMapInputData", "value": {}} if auto else \
                {"mappingMode": "defineBelow", "value": values or {}, "matchingColumns": [], "schema": []}
        return self.add(name, "dataTable", 1.1, p, col, row, **extra)

    def slack(self, name, text, col, row, channel="={{ $('Config').first().json.slack_channel }}"):
        return self.add(name, "slack", 2.3, {"select": "channel", "channelId": {"__rl": True, "mode": "name", "value": channel},
                                             "text": text, "otherOptions": {}}, col, row)

    def gmail(self, name, to, subject, message, col, row, html=False):
        return self.add(name, "gmail", 2.1, {"sendTo": to, "subject": subject, "emailType": "html" if html else "text",
                                             "message": message, "options": {"appendAttribution": False}}, col, row)

    def schedule(self, name, cron, col=0, row=0):
        return self.add(name, "scheduleTrigger", 1.2, {"rule": {"interval": [{"field": "cronExpression", "expression": cron}]}}, col, row)

    def subflow_trigger(self, col=0, row=0):
        return self.add("Start", "executeWorkflowTrigger", 1.1, {"inputSource": "passthrough"}, col, row)

    def call(self, name, target, col, row):
        return self.add(name, "executeWorkflow", 1.1, {
            "mode": "each", "workflowId": {"__rl": True, "mode": "id", "value": f"SET_ID_OF:{target}"},
            "options": {"waitForSubWorkflow": True}}, col, row)

    def llm(self, chain_name, model_name, parser_name, system, prompt, schema: dict, col, row):
        self.add(chain_name, "chainLlm", 1.5, {"promptType": "define", "text": prompt, "hasOutputParser": True,
                                               "messages": {"messageValues": [{"message": system}]}}, col, row,
                 pkg="@n8n/n8n-nodes-langchain")
        self.add(model_name, "lmChatOpenAi", 1.2, {"model": {"__rl": True, "mode": "list", "value": "gpt-4.1-mini"},
                                                   "options": {"temperature": 0}}, col, row + 1, pkg="@n8n/n8n-nodes-langchain")
        self.add(parser_name, "outputParserStructured", 1.2, {"schemaType": "manual", "inputSchema": json.dumps(schema, indent=2)},
                 col + 1, row + 1, pkg="@n8n/n8n-nodes-langchain")
        self.link(model_name, chain_name, kind="ai_languageModel")
        self.link(parser_name, chain_name, kind="ai_outputParser")
        return chain_name

    def note(self):
        body = f"## {self.name}\n{self.purpose}\n\n### Setup\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(self.setup, 1))
        self.nodes.insert(0, {"parameters": {"content": body, "height": 120 + 26 * (len(self.setup) + body.count("\n")), "width": 520, "color": 7},
                              "id": self._id("note"), "name": "About this flow", "type": "n8n-nodes-base.stickyNote",
                              "typeVersion": 1, "position": [-40, -560]})

    def export(self) -> dict:
        self.note()
        return {"name": self.name, "nodes": self.nodes, "connections": self.conn, "pinData": {},
                "settings": {"executionOrder": "v1", "timezone": TZ, "saveManualExecutions": True,
                             "callerPolicy": "workflowsFromSameOwner"},
                "meta": {"templateCredsSetupCompleted": False, "gtmAtlas": {"id": self.fid, "tags": self.tags}},
                "tags": []}


ERR = "Set this flow's error workflow to GTM-00 Error alerts (workflow settings)."


# ---------------------------------------------------------------- GTM-00 ops
def gtm00_errors():
    f = Flow("GTM-00", "GTM-00 Error alerts", "Every GTM flow points its error workflow here. One readable Slack alert per failed execution.",
             ["Create a Slack credential and pick it on Alert the channel.", "Set slack_channel in Config.",
              "In every other GTM flow: Settings, Error workflow, choose this one."], ["ops", "P28"])
    f.add("On workflow error", "errorTrigger", 1, {}, 0, 0)
    f.config({"slack_channel": "#gtm-alerts"}, 1, 0)
    f.code("Format alert", "error_format", 2, 0)
    f.slack("Alert the channel", "={{ $json.text }}", 3, 0)
    f.chain("On workflow error", "Config", "Format alert", "Alert the channel")
    return f


def gtm00_silent():
    f = Flow("GTM-00b", "GTM-00b Silent workflow watch",
             "Finds active flows that stopped running without failing. Missing runs never reach an error workflow, so this checks them daily.",
             ["Create an n8n API key (Settings, n8n API) and a Header Auth credential X-N8N-API-KEY.",
              "Set n8n_base_url and expected_hours_json in Config: workflow name to the longest normal gap in hours.", ERR], ["ops", "P29"])
    f.schedule("Every weekday 07:40", "40 7 * * 1-5")
    f.config({"n8n_base_url": "https://your-n8n.example.com", "slack_channel": "#gtm-alerts",
              "expected_hours_json": json.dumps({"GTM-06 Outbound sequence engine": 2, "GTM-07 Reply triage": 1,
                                                 "GTM-11 Daily funnel digest": 26, "GTM-12 Hiring signal watch": 26})})
    f.http("Get active workflows", "GET", "={{ $json.n8n_base_url }}/api/v1/workflows", 2, 0,
           auth=("generic", "httpHeaderAuth"), query={"active": "true", "limit": "250"})
    f.http("Get recent executions", "GET", "={{ $('Config').first().json.n8n_base_url }}/api/v1/executions", 3, 0,
           auth=("generic", "httpHeaderAuth"), query={"limit": "250"})
    f.code("Find silent workflows", "silent_watch", 4, 0)
    f.cond("Any silent?", "={{ $json.stale_count > 0 }}", "true", 5, 0)
    f.slack("Alert the channel", "={{ $json.text }}", 6, 0)
    f.chain("Every weekday 07:40", "Config", "Get active workflows", "Get recent executions", "Find silent workflows", "Any silent?")
    f.link("Any silent?", "Alert the channel", 0)
    return f


# ---------------------------------------------------------------- GTM-01 research
def gtm01_competitors():
    schema = {"type": "object", "properties": {k: {"type": "string"} for k in
              ("positioning", "pricing", "target_segments", "hiring_focus", "weaknesses", "where_we_win")}}
    schema["properties"]["recent_launches"] = {"type": "array", "items": {"type": "string"}}
    body = ("={{ JSON.stringify({ model: 'sonar-pro', temperature: 0, "
            "response_format: { type: 'json_schema', json_schema: { schema: " + json.dumps(schema) + " } }, "
            "messages: [ { role: 'system', content: 'You are a competitive intelligence analyst. Use only facts you can cite. Write unknown when a fact is not public.' }, "
            "{ role: 'user', content: `Competitor: ${$json.name} (${$json.domain}). Our company: ${$('Config').first().json.our_company}, "
            "which sells ${$('Config').first().json.our_offer}. Describe the competitor now: positioning, public pricing, target segments, launches in the last 90 days, "
            "hiring focus, weaknesses customers mention, and where we win against them.` } ] }) }}")
    f = Flow("GTM-01", "GTM-01 Competitor brief",
             "Weekly cited brief on each competitor, with what changed since last week first. Snapshots are kept, so change is measured, not guessed.",
             ["Create data table gtm_competitors (see flows/DATA_TABLES.md) and add your competitors.",
              "Create a Perplexity credential and pick it on Research competitor.", "Set our_company, our_offer and brief_to in Config.", ERR],
             ["research", "P01"])
    f.schedule("Every Monday 06:50", "50 6 * * 1")
    f.config({"our_company": "Your company", "our_offer": "what you sell, in one line", "brief_to": "sales-leads@example.com"})
    f.table("Get competitors", "get", "gtm_competitors", 2, 0, filters=[("active", "isTrue", "")])
    f.http("Research competitor", "POST", "https://api.perplexity.ai/chat/completions", 3, 0,
           auth=("predefined", "perplexityApi"), body=body, batch=(1, 2000), timeout=120000)
    f.code("Parse and compare", "competitor_parse", 4, 0)
    f.table("Save snapshot", "update", "gtm_competitors", 5, 0, filters=[("domain", "eq", "={{ $json.domain }}")],
            values={"last_snapshot_json": "={{ $json.snapshot_json }}", "last_checked_at": "={{ $json.checked_at }}"})
    f.code("Build brief", "competitor_brief", 5, 1)
    f.gmail("Send brief", "={{ $('Config').first().json.brief_to }}", "={{ $json.subject }}", "={{ $json.html }}", 6, 1, html=True)
    f.chain("Every Monday 06:50", "Config", "Get competitors", "Research competitor", "Parse and compare", "Save snapshot")
    f.link("Parse and compare", "Build brief")
    f.link("Build brief", "Send brief")
    return f


# ---------------------------------------------------------------- GTM-02 scoring
ICP = {"fit_weight": 0.6, "tiers": {"A": 65, "B": 45},
       "industries": {"logistics": 30, "manufacturing": 30, "wholesale": 20, "retail": 15, "software": 10},
       "size_bands": [{"min": 200, "max": 999, "points": 25}, {"min": 1000, "max": 4999, "points": 35}, {"min": 5000, "points": 30}],
       "countries": {"DE": 35, "AT": 30, "CH": 30},
       "hard_filters": {"min_employees": 100, "countries": ["DE", "AT", "CH"]},
       "signal_weights": {"hiring_sales": 40, "new_sales_leader": 50, "funding": 35, "expansion": 30, "tech_change": 25},
       "signal_half_life_days": 45, "signal_max_age_days": 180}


def gtm02_score():
    f = Flow("GTM-02", "GTM-02 Score accounts",
             "Sub-workflow. Ranks accounts by ICP fit plus signals that lose half their weight every 45 days. Fit alone cannot reach tier A.",
             ["Edit icp_json in Config: industries, size bands, countries, signal weights.",
              "Call it from other flows with Execute Workflow; it returns the same items with score, tier and the top signal."],
             ["scoring", "P04", "P12"])
    f.subflow_trigger()
    f.config({"icp_json": json.dumps(ICP)})
    f.code("Score and tier", "score_accounts", 2, 0)
    f.chain("Start", "Config", "Score and tier")
    return f


# ---------------------------------------------------------------- GTM-03 enrichment
def gtm03_waterfall():
    f = Flow("GTM-03", "GTM-03 Enrichment waterfall",
             "Sub-workflow. Asks providers in order and stops at the first verified result. No provider answer means no email: addresses are never guessed.",
             ["Create credentials: Hunter (Query Auth api_key), Prospeo (Header Auth X-KEY), Lusha (Header Auth api_key), NeverBounce (Query Auth key).",
              "Reorder or remove providers by rewiring; each provider is one HTTP node plus one Normalize node.",
              "Input per item: first_name, last_name, domain, optional linkedin_url, need_phone (true for call lists)."],
             ["enrichment", "P06", "P07"])
    f.subflow_trigger()
    f.config({"accept_catch_all": "false", "require_verification": "true"})
    providers = [
        ("Hunter", "hunter", "GET", "https://api.hunter.io/v2/email-finder", ("generic", "httpQueryAuth"),
         None, {"domain": "={{ $('Start').item.json.domain }}", "first_name": "={{ $('Start').item.json.first_name }}", "last_name": "={{ $('Start').item.json.last_name }}"}),
        ("Prospeo", "prospeo", "POST", "https://api.prospeo.io/enrich-person", ("generic", "httpHeaderAuth"),
         "={{ JSON.stringify({ data: { first_name: $json.first_name, last_name: $json.last_name, company_website: $json.domain, linkedin_url: $json.linkedin_url || undefined }, only_verified_email: true, enrich_mobile: $json.need_phone === true }) }}", None),
        ("Lusha", "lusha", "GET", "https://api.lusha.com/v2/person", ("generic", "httpHeaderAuth"),
         None, {"firstName": "={{ $json.first_name }}", "lastName": "={{ $json.last_name }}", "companyDomain": "={{ $json.domain }}"}),
    ]
    f.link("Start", "Config")
    for i, (label, key, method, url, auth, body, query) in enumerate(providers):
        col = 2 + i * 3
        f.http(f"Ask {label}", method, url, col, 0, auth=auth, body=body, query=query, on_error="continueRegularOutput")
        state = "'Start'" if i == 0 else f"'Normalize {providers[i - 1][0]}'"
        f.code(f"Normalize {label}", "waterfall_normalize", col + 1, 0, PROVIDER=f"'{key}'", STATE_NODE=state)
        f.cond(f"{label} found?", "={{ $json.found }}", "true", col + 2, 0)
        if i == 0:
            f.link("Config", f"Ask {label}")
        else:
            f.link(f"{providers[i - 1][0]} found?", f"Ask {label}", 1)
        f.chain(f"Ask {label}", f"Normalize {label}", f"{label} found?")
        f.link(f"{label} found?", "Collect result", 0)
    f.link(f"{providers[-1][0]} found?", "Collect result", 1)
    f.add("Collect result", "noOp", 1, {}, 11, 0)
    f.cond("Has an email?", "={{ $json.email }}", "notEmpty", 12, 0, typ="string")
    f.http("Verify with NeverBounce", "GET", "https://api.neverbounce.com/v4/single/check", 13, 0,
           auth=("generic", "httpQueryAuth"), query={"email": "={{ $json.email }}"}, on_error="continueRegularOutput")
    f.code("Finalize", "waterfall_finalize", 14, 0)
    f.chain("Collect result", "Has an email?", "Verify with NeverBounce", "Finalize")
    f.link("Has an email?", "Finalize", 1)
    return f


# ---------------------------------------------------------------- GTM-04 CRM guard
def gtm04_crm_guard():
    search_company = ("={{ JSON.stringify({ filterGroups: [ { filters: [ { propertyName: 'domain', operator: 'EQ', value: "
                      "String($json.company?.domain || '').toLowerCase().replace(/^https?:\\/\\//, '').replace(/^www\\./, '').split('/')[0] } ] } ], "
                      "properties: ['name', 'domain', 'lifecyclestage', 'hs_num_open_deals', 'hubspot_owner_id'], limit: 1 }) }}")
    search_contact = ("={{ JSON.stringify({ filterGroups: [ { filters: [ { propertyName: 'email', operator: 'EQ', value: "
                      "String($('Start').item.json.contact?.email || '').toLowerCase() } ] } ], properties: ['email', 'hubspot_owner_id', 'lifecyclestage'], limit: 1 }) }}")
    create_company = "={{ JSON.stringify({ properties: { name: $json.company?.name || $json.domain, domain: $json.domain } }) }}"
    upsert_contact = ("={{ JSON.stringify({ inputs: [ { idProperty: 'email', id: $json.email, properties: Object.fromEntries(Object.entries({ "
                      "email: $json.email, firstname: $json.contact?.first_name, lastname: $json.contact?.last_name, jobtitle: $json.contact?.title, "
                      "phone: $json.contact?.phone, hubspot_owner_id: $json.contact_exists ? undefined : ($json.owner_id || undefined) })"
                      ".filter(([k, v]) => v !== undefined && v !== null && v !== '')) } ] }) }}")
    f = Flow("GTM-04", "GTM-04 CRM guard (HubSpot)",
             "Sub-workflow. The only place that writes companies and contacts. Suppression first, then lookup by domain and email, then create or update, never duplicate.",
             ["Create a HubSpot private app token credential (scopes: crm.objects.companies, crm.objects.contacts read and write).",
              "Create data table gtm_suppression (see flows/DATA_TABLES.md).",
              "Input per item: mode (outbound or inbound), company { name, domain }, contact { email, first_name, last_name, title, phone }, optional owner_id."],
             ["crm", "P09", "P10"])
    f.subflow_trigger()
    f.table("Check suppression", "get", "gtm_suppression", 1, 0, match="anyCondition",
            filters=[("key", "eq", "={{ String($json.company?.domain || '').toLowerCase().replace(/^www\\./, '') }}"),
                     ("key", "eq", "={{ String($json.contact?.email || '').toLowerCase() }}")],
            return_all=False, alwaysOutputData=True)
    f.nodes[-1]["parameters"]["limit"] = 1
    f.hubspot("Search company by domain", "POST", "/crm/v3/objects/companies/search", 2, 0,
              body=search_company.replace("$json.company", "$('Start').item.json.company"))
    f.hubspot("Search contact by email", "POST", "/crm/v3/objects/contacts/search", 3, 0, body=search_contact)
    f.code("Plan writes", "crm_plan", 4, 0)
    f.cond("Write?", "={{ $json.action === 'write' }}", "true", 5, 0)
    f.cond("New company?", "={{ $json.create_company }}", "true", 6, 0)
    f.hubspot("Create company", "POST", "/crm/v3/objects/companies", 7, 0, body=create_company)
    f.code("Company id", "company_id", 8, 1)
    f.hubspot("Upsert contact", "POST", "/crm/v3/objects/contacts/batch/upsert", 9, 1, body=upsert_contact)
    f.hubspot("Associate contact and company", "PUT",
              "=/crm/v4/objects/contacts/{{ $json.results[0].id }}/associations/default/companies/{{ $('Company id').item.json.company_id }}",
              10, 1, on_error="continueRegularOutput")
    # the association node uses a relative path on purpose: rebuild as full URL
    f.nodes[-1]["parameters"]["url"] = ("=https://api.hubapi.com/crm/v4/objects/contacts/{{ $('Upsert contact').item.json.results[0].id }}"
                                        "/associations/default/companies/{{ $('Company id').item.json.company_id }}")
    f.code("Result", "crm_result", 11, 1)
    f.code("Skipped", "crm_skipped", 6, 2)
    f.chain("Start", "Check suppression", "Search company by domain", "Search contact by email", "Plan writes", "Write?", "New company?", "Create company", "Company id")
    f.link("New company?", "Company id", 1)
    f.chain("Company id", "Upsert contact")
    f.link("Upsert contact", "Associate contact and company")
    f.link("Associate contact and company", "Result")
    f.link("Write?", "Skipped", 1)
    return f


# ---------------------------------------------------------------- GTM-05 inbound
def gtm05_inbound():
    task_body = ("={{ JSON.stringify({ properties: { hs_task_subject: `${$json.tier === 'hot' ? 'HOT' : 'Inbound'} ${$json.intent}: ${$json.first_name} ${$json.last_name} (${$json.company || $json.domain})`, "
                 "hs_task_body: $json.message, hs_timestamp: $json.task_due, hs_task_priority: $json.tier === 'hot' ? 'HIGH' : 'MEDIUM', hs_task_type: 'CALL', "
                 "hubspot_owner_id: $json.owner_id || undefined }, associations: [ { to: { id: $json.contact_id }, types: [ { associationCategory: 'HUBSPOT_DEFINED', associationTypeId: 204 } ] } ] }) }}")
    f = Flow("GTM-05", "GTM-05 Inbound speed to lead",
             "Website and form leads: guard the payload, answer the caller at once, dedupe, write the CRM through GTM-04, tier, and put a task with an SLA in front of the owner.",
             ["Create a Header Auth credential for the webhook (your form sends it).", "Import GTM-04 and set its id on CRM guard.",
              "Set owner_ids (HubSpot owner ids, comma separated), hot_intents and slack_channel in Config.",
              "Create data table gtm_sequence_state for the nurture branch.", ERR], ["inbound", "P13", "P11"])
    f.add("Lead webhook", "webhook", 2, {"httpMethod": "POST", "path": "gtm-inbound", "authentication": "headerAuth",
                                          "responseMode": "responseNode", "options": {}}, 0, 0)
    f.code("Normalize and guard", "inbound_normalize", 1, 0)
    f.cond("Payload valid?", "={{ $json.valid }}", "true", 2, 0)
    f.add("Reply 202 accepted", "respondToWebhook", 1.1, {"respondWith": "json", "responseBody": "={{ { ok: true, status: 'accepted' } }}",
                                                          "options": {"responseCode": 202}}, 3, 0)
    f.add("Reply 400", "respondToWebhook", 1.1, {"respondWith": "json", "responseBody": "={{ { ok: false, missing: $json.missing } }}",
                                                 "options": {"responseCode": 400}}, 3, 1)
    f.add("Once per lead per day", "removeDuplicates", 2, {"operation": "removeItemsSeenInPreviousExecutions",
                                                            "dedupeValue": "={{ $json.lead.email }}:{{ $now.toFormat('yyyy-LL-dd') }}",
                                                            "options": {"scope": "node", "historySize": 20000}}, 4, 0)
    f.config({"owner_ids": "", "hot_intents": "demo,pricing,trial", "min_employees": 200, "countries": "DE,AT,CH",
              "slack_channel": "#inbound-hot"}, 5, 0)
    f.add("Shape for CRM guard", "set", 3.4, {"mode": "raw", "jsonOutput": "={{ JSON.stringify({ mode: 'inbound', company: { name: $('Normalize and guard').item.json.lead.company, domain: $('Normalize and guard').item.json.lead.domain }, contact: $('Normalize and guard').item.json.lead }) }}", "options": {}}, 6, 0)
    f.call("CRM guard", "GTM-04 CRM guard (HubSpot)", 7, 0)
    f.code("Tier and owner", "inbound_route", 8, 0)
    f.switch("Route by tier", "tier", ["hot", "warm", "cold"], 9, 0, fallback=False)
    f.hubspot("Task with SLA", "POST", "/crm/v3/objects/tasks", 10, 0, body=task_body)
    f.slack("Alert owner channel", "=:fire: Hot inbound ({{ $('Tier and owner').item.json.intent }}): {{ $('Tier and owner').item.json.first_name }} {{ $('Tier and owner').item.json.last_name }}, {{ $('Tier and owner').item.json.title }} at {{ $('Tier and owner').item.json.company || $('Tier and owner').item.json.domain }}. Task due {{ $('Tier and owner').item.json.task_due }}.", 11, 0)
    f.table("Enroll in nurture", "upsert", "gtm_sequence_state", 10, 2, filters=[("contact_key", "eq", "={{ $json.email }}")],
            values={"contact_key": "={{ $json.email }}", "email": "={{ $json.email }}", "first_name": "={{ $json.first_name }}",
                    "company": "={{ $json.company || $json.domain }}", "campaign": "inbound-nurture", "step": "0", "status": "active",
                    "next_due_at": "={{ $now.plus(1, 'day').toISO() }}", "owner_id": "={{ $json.owner_id }}"})
    f.chain("Lead webhook", "Normalize and guard", "Payload valid?", "Reply 202 accepted", "Once per lead per day", "Config", "Shape for CRM guard", "CRM guard", "Tier and owner", "Route by tier")
    f.link("Payload valid?", "Reply 400", 1)
    f.link("Route by tier", "Task with SLA", 0)
    f.link("Route by tier", "Task with SLA", 1)
    f.link("Route by tier", "Enroll in nurture", 2)
    f.link("Task with SLA", "Alert owner channel")
    return f


# ---------------------------------------------------------------- GTM-06 sequence engine
STEPS = [
    {"delay_days": 0, "subject": "{{first_name}}, a question about {{company}}",
     "body": "Hi {{first_name}},\n\n{{opener}}\n\nWould a 20 minute call next week be useful?\n\n{{sender_name}}"},
    {"delay_days": 3, "thread": True, "subject": "", "body": "Hi {{first_name}}, one more thought on this: {{proof_point}}\n\n{{sender_name}}"},
    {"delay_days": 5, "thread": True, "subject": "", "body": "Hi {{first_name}}, I will close the loop here. If timing is better later, reply with a month and I will write then.\n\n{{sender_name}}"},
]


def gtm06_sequence():
    f = Flow("GTM-06", "GTM-06 Outbound sequence engine",
             "Sends the next due step for every active contact. State lives in a data table, so replies, unsubscribes and suppressions stop the next send. No execution waits for days.",
             ["Create data tables gtm_sequence_state and gtm_suppression (see flows/DATA_TABLES.md).",
              "Create a Gmail credential for the sending mailbox. Keep daily volume per mailbox low; max_sends_per_run is the brake.",
              "Write your steps in steps_json. Placeholders are columns of gtm_sequence_state.", "Set footer to your legal footer and opt out line.", ERR],
             ["outbound", "P16", "P10"])
    f.schedule("Hourly on weekdays 8 to 17", "5 8-17 * * 1-5")
    f.config({"steps_json": json.dumps(STEPS), "max_sends_per_run": 25,
              "footer": "If this is not relevant, reply 'stop' and I will not write again."})
    f.table("Get suppression list", "get", "gtm_suppression", 2, 0, alwaysOutputData=True)
    f.table("Get due contacts", "get", "gtm_sequence_state", 3, 0,
            filters=[("status", "eq", "active"), ("next_due_at", "lte", "={{ $now.toISO() }}")], executeOnce=True, alwaysOutputData=True)
    f.code("Pick sends", "sequence_pick", 4, 0)
    f.switch("Action", "action", ["send_first", "send_followup", "suppress", "complete"], 5, 0, fallback=False)
    f.gmail("Send first email", "={{ $json.email }}", "={{ $json.subject }}", "={{ $json.body }}", 6, 0)
    f.add("Reply in thread", "gmail", 2.1, {"operation": "reply", "messageId": "={{ $json.last_message_id }}", "emailType": "text",
                                           "message": "={{ $json.body }}", "options": {"appendAttribution": False}}, 6, 1)
    f.code("Advance state", "sequence_advance", 7, 0)
    f.table("Save state", "update", "gtm_sequence_state", 8, 0, filters=[("contact_key", "eq", "={{ $json.contact_key }}")], auto=True)
    f.chain("Hourly on weekdays 8 to 17", "Config", "Get suppression list", "Get due contacts", "Pick sends", "Action", "Send first email", "Advance state", "Save state")
    f.link("Action", "Reply in thread", 1)
    f.link("Reply in thread", "Advance state")
    f.link("Action", "Advance state", 2)
    f.link("Action", "Advance state", 3)
    return f


# ---------------------------------------------------------------- GTM-07 reply triage
def gtm07_replies():
    schema = {"type": "object", "required": ["category", "confidence"], "properties": {
        "category": {"type": "string", "enum": ["interested", "question", "referral", "not_now", "not_interested", "unsubscribe", "out_of_office", "other"]},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
        "return_date": {"type": "string", "description": "ISO date the sender is back, only for out_of_office"},
        "summary": {"type": "string", "description": "one sentence, what the person wants"}}}
    task_body = ("={{ JSON.stringify({ properties: { hs_task_subject: `Reply (${$json.category}): ${$json.from}`, hs_task_body: `${$json.summary}\\n\\n${$json.text}`.slice(0, 5000), "
                 "hs_timestamp: new Date(Date.now() + 3600000).toISOString(), hs_task_priority: 'HIGH', hs_task_type: 'EMAIL' } }) }}")
    f = Flow("GTM-07", "GTM-07 Reply triage",
             "Classifies replies to outbound, then stops, snoozes, suppresses or hands off. Auto replies are caught from headers before any model call; low confidence goes to a person.",
             ["Create a Gmail credential for the sending mailbox and an OpenAI credential.",
              "Narrow the Gmail query in Watch replies to your outbound label if you use one.",
              "Set min_confidence, snooze_days and slack_channel in Config.", ERR], ["replies", "P18"])
    f.add("Watch replies", "gmailTrigger", 1.2, {"pollTimes": {"item": [{"mode": "everyMinute"}]}, "simple": False,
                                                 "filters": {"q": "in:inbox -from:me -category:promotions", "readStatus": "unread"}, "options": {}}, 0, 0)
    f.config({"min_confidence": 0.75, "snooze_days": 60, "slack_channel": "#replies"})
    f.code("Clean reply", "reply_clean", 2, 0)
    f.cond("Auto reply?", "={{ $json.auto_reply }}", "true", 3, 0)
    f.llm("Classify reply", "Model", "Reply schema",
          "You triage replies to B2B outbound emails. Classify the intent of the newest message only. "
          "interested: wants to talk or asks for a meeting. question: asks something before deciding. referral: points to another person. "
          "not_now: interested later or names a later time. not_interested: declines. unsubscribe: asks to stop or to be removed. "
          "out_of_office: automatic absence note. other: anything else. Confidence below 0.75 when the message is ambiguous.",
          "=Subject: {{ $json.subject }}\n\nMessage:\n{{ $json.text }}", schema, 4, 0)
    f.code("Plan actions", "reply_plan", 5, 0)
    f.table("Update sequence state", "update", "gtm_sequence_state", 6, -1, filters=[("contact_key", "eq", "={{ $json.contact_key }}")],
            values={"status": "={{ $json.status }}", "next_due_at": "={{ $json.next_due_at }}", "last_reply_category": "={{ $json.category }}"},
            onError="continueRegularOutput")
    f.switch("Route action", "action", ["handoff", "suppress", "human_review"], 6, 0, fallback=True)
    f.hubspot("Task for owner", "POST", "/crm/v3/objects/tasks", 7, 0, body=task_body)
    f.slack("Tell the team", "=:speech_balloon: {{ $('Plan actions').item.json.category }} from {{ $('Plan actions').item.json.from }}: {{ $('Plan actions').item.json.summary }}", 8, 0)
    f.table("Add to suppression", "upsert", "gtm_suppression", 7, 1, filters=[("key", "eq", "={{ $json.from }}")],
            values={"key": "={{ $json.from }}", "kind": "unsubscribe", "reason": "reply", "added_at": "={{ $now.toISO() }}"})
    f.slack("Ask a person", "=:eyes: Unsure ({{ $json.category }}, {{ $json.confidence }}) for {{ $json.from }}: {{ $json.summary || $json.text.slice(0, 200) }}", 7, 2)
    f.chain("Watch replies", "Config", "Clean reply", "Auto reply?")
    f.link("Auto reply?", "Plan actions", 0)
    f.link("Auto reply?", "Classify reply", 1)
    f.link("Classify reply", "Plan actions")
    f.link("Plan actions", "Update sequence state")
    f.link("Plan actions", "Route action")
    f.link("Route action", "Task for owner", 0)
    f.link("Task for owner", "Tell the team")
    f.link("Route action", "Add to suppression", 1)
    f.link("Route action", "Ask a person", 2)
    return f


# ---------------------------------------------------------------- GTM-08 call outcomes
def gtm08_calls():
    f = Flow("GTM-08", "GTM-08 Call outcome write-back",
             "Dialer webhook to CRM. A contract guard throws on unknown statuses, repeated call ids are ignored, and every CRM write is planned in code and applied by one node.",
             ["Create a Header Auth credential and configure your dialer webhook (Dialfire, Aircall, others) to send it.",
              "Adapt the STATUS map in Map outcome to your campaign statuses.", "Create a HubSpot credential and data table gtm_suppression.",
              "Set dry_run to true for the first test calls.", ERR], ["calls", "P20"])
    f.add("Dialer webhook", "webhook", 2, {"httpMethod": "POST", "path": "gtm-call-outcome", "authentication": "headerAuth",
                                            "responseMode": "responseNode", "options": {}}, 0, 0)
    f.code("Map outcome", "call_outcome_map", 1, 0)
    f.add("Reply 200", "respondToWebhook", 1.1, {"respondWith": "json", "responseBody": "={{ { ok: true, call_id: $json.call_id } }}",
                                                 "options": {"responseCode": 200}}, 2, 0)
    f.add("Ignore repeated call ids", "removeDuplicates", 2, {"operation": "removeItemsSeenInPreviousExecutions",
                                                               "dedupeValue": "={{ $json.call_id }}", "options": {"scope": "node", "historySize": 50000}}, 3, 0)
    f.config({"max_attempts": 3, "dry_run": "false", "slack_channel": "#meetings"}, 4, 0)
    f.code("Plan CRM writes", "call_outcome_plan", 5, 0)
    f.cond("Live run?", "={{ $('Config').first().json.dry_run !== 'true' }}", "true", 6, 0)
    p = {"method": "={{ $json.method }}", "url": "={{ $json.url }}", "authentication": "predefinedCredentialType",
         "nodeCredentialType": "hubspotAppToken", "sendBody": True, "specifyBody": "json", "jsonBody": "={{ JSON.stringify($json.body) }}",
         "options": {"timeout": 30000}}
    f.add("Apply to HubSpot", "httpRequest", 4.2, p, 7, 0, retryOnFail=True, maxTries=3, waitBetweenTries=2000)
    f.switch("Side effect", "side_effect", ["notify", "suppress"], 8, 0, fallback=False)
    f.nodes[-1]["parameters"]["rules"]["values"][0]["conditions"]["conditions"][0]["leftValue"] = "={{ $('Plan CRM writes').item.json.side_effect }}"
    f.nodes[-1]["parameters"]["rules"]["values"][1]["conditions"]["conditions"][0]["leftValue"] = "={{ $('Plan CRM writes').item.json.side_effect }}"
    f.slack("Meeting booked", "=:calendar: Meeting booked from call {{ $('Plan CRM writes').item.json.call_id }} (contact {{ $('Plan CRM writes').item.json.contact_id }})", 9, 0)
    f.table("Suppress contact", "upsert", "gtm_suppression", 9, 1, filters=[("key", "eq", "={{ 'hubspot:' + $('Plan CRM writes').item.json.contact_id }}")],
            values={"key": "={{ 'hubspot:' + $('Plan CRM writes').item.json.contact_id }}", "kind": "do_not_call", "reason": "call outcome", "added_at": "={{ $now.toISO() }}"})
    f.chain("Dialer webhook", "Map outcome", "Reply 200", "Ignore repeated call ids", "Config", "Plan CRM writes", "Live run?", "Apply to HubSpot", "Side effect", "Meeting booked")
    f.link("Side effect", "Suppress contact", 1)
    return f


# ---------------------------------------------------------------- GTM-09 champions
def gtm09_champions():
    search = ("={{ JSON.stringify({ filterGroups: [ { filters: [ { propertyName: 'domain', operator: 'EQ', value: $json.current_company_domain } ] } ], "
              "properties: ['name', 'domain', 'lifecyclestage', 'hubspot_owner_id'], limit: 1 }) }}")
    task = ("={{ JSON.stringify({ properties: { hs_task_subject: `Champion moved: ${$json.name} now at ${$json.current_company_domain}`, hs_task_body: $json.text, "
            "hs_timestamp: new Date(Date.now() + 86400000).toISOString(), hs_task_priority: 'HIGH', hs_task_type: 'TODO', hubspot_owner_id: $json.owner_id || undefined }, "
            "associations: $json.new_company_id ? [ { to: { id: $json.new_company_id }, types: [ { associationCategory: 'HUBSPOT_DEFINED', associationTypeId: 192 } ] } ] : [] }) }}")
    f = Flow("GTM-09", "GTM-09 Champion job change watch",
             "Weekly check of every champion's current employer. A move opens a door at the new company and flags a risk at the old account; both go to the owner.",
             ["Create data table gtm_champions and fill it from your CRM (name, linkedin_url, last_company_domain, last_title, account_owner_id).",
              "Create a Header Auth credential X-Api-Key for People Data Labs, or swap Look up person for your provider.",
              "Create a HubSpot credential. Set slack_channel in Config.", ERR], ["signals", "expansion", "P23"])
    f.schedule("Every Tuesday 06:30", "30 6 * * 2")
    f.config({"slack_channel": "#champions"})
    f.table("Get champions", "get", "gtm_champions", 2, 0, filters=[("active", "isTrue", "")])
    f.http("Look up person", "GET", "https://api.peopledatalabs.com/v5/person/enrich", 3, 0, auth=("generic", "httpHeaderAuth"),
           query={"profile": "={{ $json.linkedin_url }}", "min_likelihood": "6"}, on_error="continueRegularOutput", batch=(5, 1000))
    f.code("Detect change", "champion_detect", 4, 0)
    f.table("Save check", "update", "gtm_champions", 5, 1, filters=[("linkedin_url", "eq", "={{ $json.linkedin_url }}")],
            values={"checked_at": "={{ $json.checked_at }}", "last_change": "={{ $json.change }}"})
    f.cond("Moved?", "={{ $json.change === 'moved' }}", "true", 5, 0)
    f.hubspot("Find new company", "POST", "/crm/v3/objects/companies/search", 6, 0, body=search)
    f.code("Build alert", "champion_alert", 7, 0)
    f.hubspot("Task for owner", "POST", "/crm/v3/objects/tasks", 8, 0, body=task)
    f.slack("Tell the owner channel", "={{ $('Build alert').item.json.text }}", 9, 0)
    f.table("Record new employer", "update", "gtm_champions", 10, 0, filters=[("linkedin_url", "eq", "={{ $('Build alert').item.json.linkedin_url }}")],
            values={"last_company_domain": "={{ $('Build alert').item.json.current_company_domain }}", "last_title": "={{ $('Build alert').item.json.current_title }}",
                    "changed_at": "={{ $now.toISO() }}"})
    f.chain("Every Tuesday 06:30", "Config", "Get champions", "Look up person", "Detect change", "Moved?", "Find new company", "Build alert", "Task for owner", "Tell the owner channel", "Record new employer")
    f.link("Detect change", "Save check")
    return f


# ---------------------------------------------------------------- GTM-10 meeting prep
def gtm10_meeting_prep():
    schema = {"type": "object", "properties": {"why_now": {"type": "string"}, "who": {"type": "string"},
                                               "questions": {"type": "array", "items": {"type": "string"}, "maxItems": 4},
                                               "risks": {"type": "string"}}, "required": ["why_now", "who", "questions"]}
    search = ("={{ JSON.stringify({ filterGroups: [ { filters: [ { propertyName: 'email', operator: 'EQ', value: $json.email } ] } ], "
              "properties: ['firstname', 'lastname', 'jobtitle', 'company', 'lifecyclestage', 'hs_lead_status', 'notes_last_updated'], limit: 1 }) }}")
    f = Flow("GTM-10", "GTM-10 Meeting prep brief",
             "Thirty to ninety minutes before an external meeting, the rep gets a short brief built from CRM facts. The model writes only from the facts it is given.",
             ["Create Google Calendar, HubSpot, OpenAI and Slack credentials.", "Set own_domains (your email domains) and slack_channel in Config.", ERR],
             ["calls", "P21"])
    f.schedule("Every 30 minutes on weekdays", "*/30 7-18 * * 1-5")
    f.config({"own_domains": "yourcompany.com", "slack_channel": "#meeting-prep"})
    f.add("Upcoming meetings", "googleCalendar", 1.2, {"operation": "getAll", "calendar": {"__rl": True, "mode": "list", "value": "primary"},
                                                       "returnAll": True, "options": {"timeMin": "={{ $now.plus(30, 'minutes').toISO() }}",
                                                                                      "timeMax": "={{ $now.plus(90, 'minutes').toISO() }}",
                                                                                      "singleEvents": True, "orderBy": "startTime"}}, 2, 0, alwaysOutputData=False)
    f.code("External attendees", "meeting_attendees", 3, 0)
    f.add("Only new attendees", "removeDuplicates", 2, {"operation": "removeItemsSeenInPreviousExecutions",
                                                         "dedupeValue": "={{ $json.event_id }}:{{ $json.email }}", "options": {"scope": "node", "historySize": 10000}}, 4, 0)
    f.hubspot("Find contact in CRM", "POST", "/crm/v3/objects/contacts/search", 5, 0, body=search)
    f.code("Build context", "meeting_context", 6, 0)
    f.llm("Write brief", "Model", "Brief schema",
          "You prepare a sales rep for a meeting in under a minute of reading. Use only the facts given. If a fact is missing, say so; do not guess. Short sentences.",
          "=Facts as JSON:\n{{ JSON.stringify($json.facts) }}", schema, 7, 0)
    f.code("Format for Slack", "meeting_format", 8, 0)
    f.slack("Send brief", "={{ $json.text }}", 9, 0)
    f.chain("Every 30 minutes on weekdays", "Config", "Upcoming meetings", "External attendees", "Only new attendees", "Find contact in CRM", "Build context", "Write brief", "Format for Slack", "Send brief")
    return f


# ---------------------------------------------------------------- GTM-11 digest
def gtm11_digest():
    def count(prop, extra=None):
        flt = [f"{{ propertyName: '{prop}', operator: 'GTE', value: String(Date.now() - 86400000) }}"] + (extra or [])
        return "={{ JSON.stringify({ filterGroups: [ { filters: [ " + ", ".join(flt) + " ] } ], limit: 1 }) }}"
    f = Flow("GTM-11", "GTM-11 Daily funnel digest",
             "Every weekday morning: new contacts, new deals and meetings in the last 24 hours. Zero or below minimum is an ALERT, which catches the failures that never throw.",
             ["Create HubSpot and Slack credentials.", "Set minimums_json and slack_channel in Config.", ERR], ["reporting", "P27"])
    f.schedule("Weekdays 07:50", "50 7 * * 1-5")
    f.config({"slack_channel": "#gtm-daily", "minimums_json": json.dumps({"new_contacts": 5})})
    f.hubspot("Contacts created", "POST", "/crm/v3/objects/contacts/search", 2, 0, body=count("createdate"))
    f.hubspot("Deals created", "POST", "/crm/v3/objects/deals/search", 3, 0, body=count("createdate"))
    f.hubspot("Meetings booked", "POST", "/crm/v3/objects/meetings/search", 4, 0, body=count("hs_createdate"))
    for n in f.nodes:
        if n["name"] in ("Deals created", "Meetings booked"):
            n["executeOnce"] = True
    f.code("Build digest", "digest_build", 5, 0)
    f.slack("Post digest", "={{ $json.text }}", 6, 0)
    f.chain("Weekdays 07:50", "Config", "Contacts created", "Deals created", "Meetings booked", "Build digest", "Post digest")
    return f


# ---------------------------------------------------------------- GTM-12 hiring signals
def gtm12_hiring():
    url = ("={{ $json.ats === 'greenhouse' ? `https://boards-api.greenhouse.io/v1/boards/${$json.board_token}/jobs` : "
           "$json.ats === 'lever' ? `https://api.lever.co/v0/postings/${$json.board_token}?mode=json` : "
           "`https://api.ashbyhq.com/posting-api/job-board/${$json.board_token}` }}")
    f = Flow("GTM-12", "GTM-12 Hiring signal watch",
             "Daily read of public job boards (Greenhouse, Lever, Ashby) for target accounts. New roles that match your buyer personas become signals for GTM-02 scoring.",
             ["Create data tables gtm_watch_accounts and gtm_signals (see flows/DATA_TABLES.md).",
              "Set persona_regex to the roles that mean a buying window for you.", "No API keys needed: these boards are public.", ERR],
             ["signals", "P03"])
    f.schedule("Every weekday 06:10", "10 6 * * 1-5")
    f.config({"persona_regex": "(sales|revenue|revops|business development|account executive|sdr|bdr|vertrieb)", "slack_channel": "#signals"})
    f.table("Get watched accounts", "get", "gtm_watch_accounts", 2, 0, filters=[("active", "isTrue", "")])
    f.http("Read job board", "GET", url, 3, 0, on_error="continueRegularOutput", batch=(5, 500))
    f.code("Flatten and match", "jobs_flatten", 4, 0)
    f.add("Only new jobs", "removeDuplicates", 2, {"operation": "removeItemsSeenInPreviousExecutions", "dedupeValue": "={{ $json.dedupe_key }}",
                                                    "options": {"scope": "node", "historySize": 50000}}, 5, 0)
    f.table("Save signal", "insert", "gtm_signals", 6, 0, values={"domain": "={{ $json.domain }}", "type": "hiring_sales",
                                                                  "date": "={{ ($json.updated || $now.toISO()).slice(0, 10) }}",
                                                                  "note": "={{ $json.title }} ({{ $json.location }})", "url": "={{ $json.url }}"})
    f.add("Summarize", "aggregate", 1, {"aggregate": "aggregateAllItemData", "destinationFieldName": "jobs", "options": {}}, 7, 0)
    f.slack("Post signals", "=:mag: {{ $json.jobs.length }} new hiring signals\n{{ $json.jobs.slice(0, 20).map(j => `- ${j.domain}: ${j.note}`).join('\\n') }}", 8, 0)
    f.chain("Every weekday 06:10", "Config", "Get watched accounts", "Read job board", "Flatten and match", "Only new jobs", "Save signal", "Summarize", "Post signals")
    return f


BUILDERS = [gtm00_errors, gtm00_silent, gtm01_competitors, gtm02_score, gtm03_waterfall, gtm04_crm_guard, gtm05_inbound,
            gtm06_sequence, gtm07_replies, gtm08_calls, gtm09_champions, gtm10_meeting_prep, gtm11_digest, gtm12_hiring]


def build() -> dict[str, dict]:
    out = {}
    for b in BUILDERS:
        flow = b()
        wf = flow.export()
        slug = flow.fid.lower() + "-" + "-".join(flow.name.split(" ", 1)[1].lower().replace("(", "").replace(")", "").split())
        out[slug] = wf
    return out


def main() -> int:
    check = "--check" in sys.argv
    bad = 0
    for slug, wf in build().items():
        path = ROOT / "flows" / slug / "workflow.json"
        text = json.dumps(wf, indent=2, ensure_ascii=False) + "\n"
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                print(f"out of date: {path.relative_to(ROOT)}")
                bad += 1
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            print(f"wrote {path.relative_to(ROOT)} ({len(wf['nodes'])} nodes)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
