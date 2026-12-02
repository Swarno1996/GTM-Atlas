---
name: gtm-atlas
description: Plan, design, build, review or fix go-to-market automation and agents (n8n workflows and Langdock agents for prospecting, enrichment, CRM sync, inbound routing, sequences, reply triage, call outcomes, signals, reporting) with the GTM-Atlas method, rules and workflow library. Use when asked to create, improve or audit a GTM, sales, marketing, RevOps or customer success workflow, or to work through an organization's GTM context (CRM health, process inventory, role interviews, opportunity map, outcomes).
license: MIT
---

# GTM-Atlas

Build GTM automation that survives production: one owner per job, state outside executions, nothing invented, every failure loud. The rules below come from reading 2,426 public n8n workflows, keeping what works and naming what fails. Full reference: https://github.com/Swarno1996/GTM-Atlas

If this skill folder contains `references/` (the modules), `method/` (the ten steps), `templates/` (the context pack), `flows/` (14 workflows with unit tested logic) and `scripts/validate_workflow.py`, use them (in the GitHub repository the same files live in `modules/`, `method/`, `templates/gtm-context/`, `flows/` and `tools/`): read the module for the job, start from the nearest flow, lint the result. If only this file is available, the rules here are enough to build and check a flow.

## Context first

A flow is only right for the organization it runs in. Before designing, look for the user's **context pack** (files named `01-organization.md`, `02-crm.md`, `03-processes.md`, `04-interviews/`, `05-opportunities.md`, `06-outcomes.md`, `07-build-brief.md`, `08-results.md`, `PLAYBOOK.md`) and read what is there. Use it for the CRM objects, stage ids, owners, segments, consent rules and the playbook.

If there is no pack, say which parts the build needs and offer the method: ten steps in `method/` (Import, Reference, Database, Knowledge, Interviews, Map, Outcomes, Setup, Build, Learn), each ending with one file of the pack, templates in `templates/`. A user who wants a flow now still gets one: ask only the questions below, build, and note which assumptions a context file would replace.

When helping with a method step, work in the step's template: draft from what the user gives you (documents, CRM read access, interview notes), mark what you inferred, and let the person confirm it. In step 2 ask for the goals, the revenue by stage (volume, conversion, time) and the leaks; weigh every later choice against them. In step 5 match every interview answer with the CRM data and flag what does not match. In step 6 sort every task into Automate, Integrate, Agent, Assist or Keep human, and keep negotiation, relationships and irreversible actions human. In step 7 no pilot without a measured baseline, a target, a cost to run, an owner and a list of what stays manual.

Before a flow goes live: the CRM records it touches are deduped and no other flow or tool does the same job; 25 to 50 real records were run and every output was read against an accuracy bar set beforehand; each user team has a champion; the old manual step is switched off. After the pilot: scale, fix or cut, and every flow keeps an owner, a version and a retirement rule.

## The way through

1. **Name the job.** Map the request to one or more patterns (table below). Most requests are a composition of existing jobs, not a new one.
2. **Reuse before you build.** If an Atlas flow covers the job, adapt it. Scoring, enrichment and CRM writes are sub-workflows (GTM-02, GTM-03, GTM-04): call them, never re-implement them inside another flow. Otherwise search **Atlas Workflow Sea** (`references/sea_index.csv`, or https://github.com/Swarno1996/Atlas-Workflow-Sea): 332 working n8n workflows and 3 Langdock specs by function and subfunction (sales, marketing, customer success, revops, research, product, operations, engineering, AI building blocks, productivity). Start from the closest one, lint it, and bring it up to these rules; say which one you started from. Pick the tool per job: CRM native workflows for simple rules inside the CRM, n8n for flows across systems, Langdock or a similar governed workspace for agents people talk to, code for heavy logic that needs tests.
3. **Write the plan in five lines** before any JSON: trigger; config values; steps in order with the free checks first; where state lives; every write and its failure path. Show it to the user when the job is new or touches customer contact.
4. **Build** the workflow JSON with the node shapes in "n8n build rules". Put branching logic in Code nodes that can be tested with fixtures.
5. **Check** with `python scripts/validate_workflow.py workflow.json` when available, else walk the checklist at the end of this file. Fix every error.
6. **Deliver**: `workflow.json`, a README with a Mermaid graph, the setup steps (credentials, data tables, sub-workflow ids, config), and test data for one dry run. State what was not tested live.

Ask the user only what changes the build: CRM (default HubSpot), mailbox or sequencer, data providers they pay for, countries they sell into (consent rules differ), and who owns the alerts.

## Patterns

| ID | Job | Atlas flow | Key rule |
|---|---|---|---|
| P01 | Competitor brief with change tracking | GTM-01 | cited research, store snapshots, report the diff |
| P02 | Local market scan | planned | compute metrics in code, model interprets |
| P03 | Hiring signal watch | GTM-12 | public ATS boards, Remove Duplicates across runs |
| P04, P12 | Account scoring | GTM-02 | fit plus decaying signals; fit alone never reaches tier A; LLM only as second opinion |
| P05, P08 | List intake, company records | planned | provenance per row, authoritative sources first |
| P06, P07 | Enrichment waterfall and verification | GTM-03 | providers in order, stop at first verified result, never guess |
| P09, P10 | CRM guard and suppression | GTM-04 | suppression, lookup by domain and email, upsert, one door |
| P11, P13 | Inbound speed to lead and routing | GTM-05 | guard payload, respond 202, dedupe, owner plus SLA task |
| P14 | Conversational qualification | planned | bot hands off the moment a person takes over |
| P15, P17 | Grounded first line, sequencer handoff | planned | drafts into state fields, one sequencer per contact |
| P16 | Stateful sequence | GTM-06 | state table, check suppression before each send, thread follow-ups |
| P18 | Reply triage | GTM-07 | headers first, closed labels with confidence, low confidence to a person |
| P19 | Meeting booking | planned | qualify first, real calendar |
| P20 | Call outcome write-back | GTM-08 | contract guard throws on unknown status, plan then apply |
| P21, P22 | Meeting prep, transcript to actions | GTM-10 | facts in, brief out; actions only through explicit tools |
| P23 | Champion job change | GTM-09 | compare normalized domains weekly, alert door and risk |
| P24, P25 | Account health, review mining | planned | short action list, not a dashboard |
| P27 | Funnel digest | GTM-11 | zero or below minimum is an ALERT |
| P28, P29 | Errors and silent stops | GTM-00, GTM-00b | one error workflow; watchdog for flows that stopped running |
| P30 | Webhook authenticity | in GTM-05, GTM-08 | header auth or HMAC over the raw body with a time window |
| P31 | Closed lost re-engagement | planned | a watch row per lost deal with `next_check_at` and a check count; stop on reopen, open deal or suppression |

## Rules that are never traded away

- **G-01** The CRM is the source of truth for people and accounts. Tables hold flow state only.
- **G-02** Every company and contact write goes through one CRM guard: suppression, lookup by normalized domain and email, then create or update. Two runs of the same input change nothing the second time.
- **G-03** Spend credits last: filters, tier, cooldown, suppression and the CRM check run before any paid reveal or model call.
- **G-04** Never invent data: no guessed or pattern-generated emails, no estimated figures. Missing stays missing.
- **G-05** Decide in code, write in one place. A dry run is one flag.
- **G-06** State lives outside the execution. No Wait longer than a day; sequences are rows with `step`, `status`, `next_due_at`.
- **G-07** Fail loudly (error workflow) and watch for silence (zero alerts, watchdog).
- **G-08** The model writes and classifies; code counts and decides. Every model output has a schema, closed labels, temperature 0 for classification, a confidence gate and a deterministic fallback.
- **G-09** One owner per job: shared steps are sub-workflows.
- **G-10** People own judgment calls: low confidence, handoffs, escalations, anything sent to a customer from a transcript.
- **G-11** Every touch respects the person: opt out in every message, honoured within one run, suppression checked before each send. Germany is strict: advertising email needs prior express consent from businesses too (UWG section 7); B2B cold calls need at least presumed consent based on concrete facts. Not legal advice; ask the user for their legal basis per country and channel.
- **G-12** Measure every decision: a note, a ledger row or a log line says what was decided and why.

Precedence when instructions collide: law and consent, then the user's words, then their `PLAYBOOK.md`, then these rules, then flow defaults, then whatever a template happens to do.

## Stage rules in one line each

- Keys: domain without scheme, `www.` and path; email lower case; company name without legal form; phone E.164.
- Enrichment: record every attempt per provider; a provider error is a miss, not a failure (`onError: continueRegularOutput`); verify emails before any send (drop `invalid`, drop `catchall` unless the user accepts it); call lists need a valid phone; never use masked values or numbers a provider flags do not call.
- CRM: outbound skips customers and accounts with open deals; inbound never skips and keeps the existing owner; never overwrite an owner; associate contact, company, task and note in the same run.
- Inbound: reject a payload without email and company domain with 400 and the missing fields; respond before enrichment; hot needs intent plus fit; free mail domains are never hot; tasks carry an SLA.
- Outbound: only `active` rows send; follow-ups reply in thread; cap sends per run and mailbox; ground the first line in a fact with a source or use the plain template; a model never sends.
- Replies: auto replies by header before any model; strip quoted history; categories `interested`, `question`, `referral`, `not_now`, `not_interested`, `unsubscribe`, `out_of_office`, `other`; below the gate pause the sequence and ask a person.
- Calls: map dialer statuses to `meeting_booked`, `not_interested`, `no_answer`, `callback`, `wrong_number`, `do_not_call`; ignore repeated call ids; no answer retries next business day up to three times.
- Signals: a signal is a row (`domain`, `type`, `date`, `note`, `url`); signals lose half their weight every 45 days and drop after 180. A watch only sees the accounts it watches (GTM-12 reads `gtm_watch_accounts`): for any other account "no signal" means "not looked", so say which.
- Reports: computed from records, one channel, fixed time; zero is an alarm.

## n8n build rules

Verified on n8n 2.49.8 by importing all Atlas flows and running five of them end to end.

- **Config pattern.** A Set node named `Config` right after the trigger holds tunables. Set replaces the items it passes on, so later nodes read trigger data by name (`$('Start').item.json`, `$('Lead webhook').first().json`), never through `$json`.
- **Sub-workflows** start with Execute Workflow Trigger (`inputSource: passthrough`), take one item per call (callers use Execute Workflow `mode: each`), return the output of the last node that ran, and must be **published** in n8n 2.x before production executions can call them.
- **Pairing.** `$('Node').item` follows paired items through HTTP, Set, If, Switch. In a Code node that runs once for all items and changes the item count, read earlier nodes with `.first()`, `.all()` or `.itemMatching(i)`.
- **Lookups** that run once per execution: `executeOnce: true`. Lookups that may return nothing: `alwaysOutputData: true`.
- **Idempotency:** Remove Duplicates `removeItemsSeenInPreviousExecutions` with a composed key, or the CRM or a table when flows share the memory.
- **State:** Data Table nodes referenced by name (`dataTableId: { __rl: true, mode: "name", value: "gtm_sequence_state" }`).
- **HTTP Request:** always a timeout; retry on fail (3 tries, 2000 ms) or an explicit error path; batching for per item calls; credentials, never keys in parameters.
- **Webhooks:** header auth at least; `responseMode: responseNode`; Respond to Webhook early, work continues after it.
- **Errors:** settings `executionOrder: v1`, a timezone, and the shared error workflow.
- **Order of writes:** chain writes that must happen in order; never rely on the order n8n runs Switch or If branches. Write the state that prevents a repeat before a side effect that cannot be repeated, or make the side effect idempotent.
- **Dry run:** produces the planned operations as items and applies none; reads still run. Show the expected dry run output in the README.
- **Every flow** carries a sticky note with purpose and numbered setup steps.

Parameter shapes that import cleanly (versions the current n8n loads):

```json
{"type":"n8n-nodes-base.scheduleTrigger","typeVersion":1.2,"parameters":{"rule":{"interval":[{"field":"cronExpression","expression":"50 7 * * 1-5"}]}}}
{"type":"n8n-nodes-base.webhook","typeVersion":2,"parameters":{"httpMethod":"POST","path":"gtm-inbound","authentication":"headerAuth","responseMode":"responseNode","options":{}}}
{"type":"n8n-nodes-base.respondToWebhook","typeVersion":1.1,"parameters":{"respondWith":"json","responseBody":"={{ { ok: true } }}","options":{"responseCode":202}}}
{"type":"n8n-nodes-base.set","typeVersion":3.4,"parameters":{"assignments":{"assignments":[{"id":"a1","name":"slack_channel","value":"#gtm","type":"string"}]},"options":{}}}
{"type":"n8n-nodes-base.code","typeVersion":2,"parameters":{"mode":"runOnceForEachItem","jsCode":"const x = $('Start').item.json;\nreturn { json: { ...x, ok: true } };"}}
{"type":"n8n-nodes-base.httpRequest","typeVersion":4.2,"retryOnFail":true,"maxTries":3,"waitBetweenTries":2000,"parameters":{"method":"POST","url":"https://api.hubapi.com/crm/v3/objects/contacts/search","authentication":"predefinedCredentialType","nodeCredentialType":"hubspotAppToken","sendBody":true,"specifyBody":"json","jsonBody":"={{ JSON.stringify({ filterGroups: [ { filters: [ { propertyName: 'email', operator: 'EQ', value: $json.email } ] } ], limit: 1 }) }}","options":{"timeout":30000}}}
{"type":"n8n-nodes-base.if","typeVersion":2.2,"parameters":{"conditions":{"options":{"caseSensitive":true,"leftValue":"","typeValidation":"loose","version":2},"conditions":[{"id":"c1","leftValue":"={{ $json.found }}","rightValue":"","operator":{"type":"boolean","operation":"true","singleValue":true}}],"combinator":"and"},"options":{}}}
{"type":"n8n-nodes-base.switch","typeVersion":3.2,"parameters":{"rules":{"values":[{"outputKey":"hot","renameOutput":true,"conditions":{"options":{"caseSensitive":true,"leftValue":"","typeValidation":"strict","version":2},"combinator":"and","conditions":[{"id":"s1","leftValue":"={{ $json.tier }}","rightValue":"hot","operator":{"type":"string","operation":"equals"}}]}}]},"options":{}}}
{"type":"n8n-nodes-base.removeDuplicates","typeVersion":2,"parameters":{"operation":"removeItemsSeenInPreviousExecutions","dedupeValue":"={{ $json.dedupe_key }}","options":{"scope":"node","historySize":20000}}}
{"type":"n8n-nodes-base.dataTable","typeVersion":1.1,"parameters":{"operation":"get","dataTableId":{"__rl":true,"mode":"name","value":"gtm_suppression"},"matchType":"anyCondition","filters":{"conditions":[{"keyName":"key","condition":"eq","keyValue":"={{ $json.email }}"}]},"returnAll":true}}
{"type":"n8n-nodes-base.dataTable","typeVersion":1.1,"parameters":{"dataTableId":{"__rl":true,"mode":"name","value":"gtm_signals"},"columns":{"mappingMode":"defineBelow","value":{"domain":"={{ $json.domain }}","type":"hiring_sales"},"matchingColumns":[],"schema":[]}}}
{"type":"n8n-nodes-base.dataTable","typeVersion":1.1,"parameters":{"operation":"update","dataTableId":{"__rl":true,"mode":"name","value":"gtm_sequence_state"},"matchType":"allConditions","filters":{"conditions":[{"keyName":"contact_key","condition":"eq","keyValue":"={{ $json.contact_key }}"}]},"columns":{"mappingMode":"autoMapInputData","value":{}}}}
{"type":"n8n-nodes-base.executeWorkflowTrigger","typeVersion":1.1,"parameters":{"inputSource":"passthrough"}}
{"type":"n8n-nodes-base.executeWorkflow","typeVersion":1.1,"parameters":{"mode":"each","workflowId":{"__rl":true,"mode":"id","value":"SET_ID_OF:GTM-04 CRM guard (HubSpot)"},"options":{"waitForSubWorkflow":true}}}
{"type":"n8n-nodes-base.slack","typeVersion":2.3,"parameters":{"select":"channel","channelId":{"__rl":true,"mode":"name","value":"#gtm-alerts"},"text":"={{ $json.text }}","otherOptions":{}}}
{"type":"n8n-nodes-base.gmail","typeVersion":2.1,"parameters":{"sendTo":"={{ $json.email }}","subject":"={{ $json.subject }}","emailType":"text","message":"={{ $json.body }}","options":{"appendAttribution":false}}}
{"type":"n8n-nodes-base.errorTrigger","typeVersion":1,"parameters":{}}
{"type":"@n8n/n8n-nodes-langchain.chainLlm","typeVersion":1.5,"parameters":{"promptType":"define","text":"=Message:\n{{ $json.text }}","hasOutputParser":true,"messages":{"messageValues":[{"message":"You classify ..."}]}}}
{"type":"@n8n/n8n-nodes-langchain.outputParserStructured","typeVersion":1.2,"parameters":{"schemaType":"manual","inputSchema":"{\"type\":\"object\",\"properties\":{\"category\":{\"type\":\"string\",\"enum\":[\"a\",\"b\"]},\"confidence\":{\"type\":\"number\"}},\"required\":[\"category\",\"confidence\"]}"}}
{"type":"@n8n/n8n-nodes-langchain.lmChatOpenAi","typeVersion":1.2,"parameters":{"model":{"__rl":true,"mode":"list","value":"gpt-4.1-mini"},"options":{"temperature":0}}}
```

A Data Table node without `operation` inserts a row (the `gtm_signals` line above); `get`, `update` and `upsert` take `filters`.

Connections: `"connections": { "A": { "main": [[{ "node": "B", "type": "main", "index": 0 }], [ ...second output... ]] } }`. A model connects to its chain with `"ai_languageModel"`, a parser with `"ai_outputParser"`, both from the sub node to the chain. Workflow settings: `{"executionOrder":"v1","timezone":"Europe/Berlin"}`.

Vendor facts used most (checked Nov 2026): HubSpot search `POST /crm/v3/objects/{type}/search`; contact upsert `POST /crm/v3/objects/contacts/batch/upsert` with `idProperty: email`; association type ids (HUBSPOT_DEFINED): task to contact 204, task to company 192, task to deal 216, note to contact 202, note to company 190, note to deal 214, contact to company 279, deal to company 341 (5 for the primary company); a deal is lost when `dealstage` equals its pipeline's closed lost stage id (`closedlost` in the default pipeline, others from `GET /crm/v3/pipelines/deals`); default association `PUT /crm/v4/objects/contacts/{id}/associations/default/companies/{id}`. Prospeo `POST /enrich-person`, header `X-KEY`, answer in `person.email` with `status: VERIFIED`. Lusha `GET /v2/person`, header `api_key`, answer in `contact.data.emailAddresses[]` and `phoneNumbers[]` with `doNotCall`. Hunter `GET /v2/email-finder`. NeverBounce `GET /v4/single/check`, result `valid`, `invalid`, `catchall`, `disposable`, `unknown`. Public job boards: Greenhouse `boards-api.greenhouse.io/v1/boards/{token}/jobs`, Lever `api.lever.co/v0/postings/{slug}?mode=json`, Ashby `api.ashbyhq.com/posting-api/job-board/{name}`.

## Reviewing an existing workflow

Lint it, then check it against the defaults that fail:

- an AI node that guesses an email or a pattern generator (G-04)
- follow-ups as Wait chains of days (G-06)
- a sheet used as the CRM, or records created without a lookup (G-01, G-02)
- a model that returns the lead score (G-08)
- placeholder API bases such as `api.your-company.example` that look complete and run nowhere
- No Op nodes named like real nodes, empty `connections` (a stripped export)
- webhooks without authentication; secrets in parameters
- an Agent node for a fixed three step job; a digest that never alerts on zero

Report findings as: what breaks, the rule, the smallest fix.

## Checklist before delivering

- [ ] trigger present, every node reachable, names unique
- [ ] Config after the trigger; nothing reads trigger data through `$json` after it
- [ ] free checks before paid calls; suppression before every send
- [ ] every write goes through the CRM guard or a single apply node
- [ ] state for anything longer than one execution lives in a table or the CRM
- [ ] every HTTP node: timeout and retry or error path; credentials only
- [ ] every model step: schema, closed labels, confidence gate, fallback; it never sends
- [ ] webhook authenticated and answered early
- [ ] error workflow set; silence covered by a digest or the watchdog
- [ ] sticky note with purpose and setup; README with graph and test data
- [ ] what was not tested live is stated

## Learning and sync

- When the user corrects a flow, offer to record the correction in their `PLAYBOOK.md` as `L-xx (date) rule. Reason: ...`. Playbook rules outrank these rules, except law and consent.
- When the conversation reveals a change in the business (a new segment, stage, tool, owner or consent rule), offer the exact line to add to the matching context file, so every AI tool the team uses works from the same facts.
- After a pilot, add the week's numbers to `08-results.md` against the baseline in `06-outcomes.md`; report the change, not impressions.
- When a playbook rule holds beyond one company, or a workflow is general and works, suggest contributing it: rules to GTM-Atlas, workflows to Atlas Workflow Sea.
