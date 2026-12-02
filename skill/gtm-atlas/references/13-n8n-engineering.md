# 13 n8n engineering

The rules the linter checks (`tools/validate_workflow.py`, ids E-01 to E-09) and the patterns that make n8n flows survive production. Verified against n8n 2.49.8 (Nov 2026) by importing all Atlas flows and running five of them end to end (`tests/e2e/run_e2e.py`).

## Checked by the linter

| ID | Rule |
|---|---|
| E-01 | The workflow has a name, node names and ids are unique, and every connection points at a node that exists. |
| E-02 | There is a trigger and every node is reachable from it (AI sub nodes count through their parent). |
| E-03 | No deprecated nodes and no No Op nodes standing in for real ones. Function, Function Item and the LangChain Code node are errors: n8n 2.x refuses to import them, so rebuild them with supported nodes. Cron, Start and Interval are warnings. |
| E-04 | No secrets in parameters: keys, tokens and passwords live in credentials. Credential ids from another instance are reselected after import. |
| E-05 | Every HTTP Request has a timeout and either retry on fail (3 tries, 2 s) or an explicit error path. |
| E-06 | Every webhook authenticates (header auth, or a signature check in code). |
| E-07 | No Wait longer than a day inside an execution; long timing is state in a table ([G-06]). |
| E-08 | Every Code node parses. |
| E-09 | `executionOrder` is `v1`. |

## Patterns

| ID | Rule |
|---|---|
| E-10 | One error workflow (GTM-00) for every flow, set in each flow's settings. It posts the workflow, the failing node, the message and a link. |
| E-11 | A watchdog (GTM-00b) lists active flows whose last run is older than their expected gap. Missing runs never reach an error workflow. |
| E-12 | **Config pattern.** A Set node named `Config` right after the trigger holds every tunable value. Set replaces the items it passes on, so nodes after it read trigger data by name (`$('Start').item.json`, `$('Watch replies').item.json`), never through `$json`. The end to end run caught exactly this bug. |
| E-13 | **Sub-workflows take one item.** Callers use Execute Workflow with mode `each`. A sub-workflow returns the output of the last node that ran; with one item per call there is exactly one path and one answer. (From `executeWorkflowTrigger` 1.3, n8n can merge runs per branch, but one item per call stays the simplest correct contract.) |
| E-14 | **Publish sub-workflows.** In n8n 2.x a production execution calls the published version of a sub-workflow; an unpublished one fails with "Workflow is not active and cannot be executed". Manual test runs use the draft. Publish after every change. |
| E-15 | **Reference by name and pairing.** `$('Node').item` follows paired items back through the graph; it works through HTTP, Set, If and Switch. A Code node in all items mode that returns a different number of items breaks pairing for nodes before it; read those with `.first()`, `.all()` or `.itemMatching(i)`. |
| E-16 | `executeOnce` for lookups that must run once per execution (the list of due contacts), `alwaysOutputData` for lookups that may return nothing, so the flow continues with an empty result instead of stopping. |
| E-17 | Remove Duplicates with `removeItemsSeenInPreviousExecutions` and a composed key is the native way to make polling and webhook flows idempotent. Use the CRM or a table when the memory must be shared between flows. |
| E-18 | Data tables (native, by name) hold flow state: suppression, sequence rows, watch lists, snapshots. Reference them by name (`mode: name`) so a flow imports into another instance unchanged. Schemas: `flows/DATA_TABLES.md`. |
| E-19 | Respond to Webhook early, then continue: nodes after the response keep running, and the caller is not held for enrichment or CRM latency. |
| E-20 | Rate limits: use the HTTP node's batching option (`batchSize`, `batchInterval`) for per item calls; read provider limits from their docs and stay under them. |
| E-21 | Plan then apply: a Code node produces `{ method, url, body }` operations and one HTTP node with expressions in method, URL and body applies them. Dry run is an If before the apply. |
| E-22 | Keep Code node logic in files and test it with fixtures outside n8n; build the workflow JSON from those files (`tools/build_flows.py`), so a flow never drifts from its tests. |
| E-23 | Node versions: use versions that the current n8n still loads and that exports show in the wild. The Atlas flows use Webhook 2, Respond to Webhook 1.1, Schedule 1.2, HTTP Request 4.2, Code 2, If 2.2, Switch 3.2, Set 3.4, Remove Duplicates 2, Data Table 1.1, Execute Workflow 1.1, Gmail 2.1, Slack 2.3, Basic LLM Chain 1.5, Structured Output Parser 1.2, OpenAI Chat Model 1.2. Defaults in the n8n source today are higher (HTTP 4.5, If 2.4, Switch 3.5, Set 3.5, Webhook 2.3); the editor upgrades a node when you open and save it. |
| E-24 | Every flow carries a sticky note with its purpose and numbered setup steps, and its timezone in settings. |
| E-25 | **Order of writes.** When one write must happen before another, chain them; never rely on the order in which n8n runs the branches of a Switch or If. Write the state that prevents a repeat before a side effect that cannot be repeated safely, or make the side effect idempotent (search before create, an external id, Remove Duplicates). |
| E-26 | **Dry run.** A dry run produces the planned operations as items (method, target, body or the row to write) and applies none of them; reads still run. The flow's README shows the expected dry run output for its test data. |

[G-06]: 01-principles.md
