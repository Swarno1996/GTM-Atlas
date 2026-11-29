# 01 Principles

The rules every other module answers to. Each one exists because a source workflow broke it and paid for it.

| ID | Rule | Why |
|---|---|---|
| G-01 | **The CRM is the source of truth for people and accounts.** Sheets, Airtable and data tables hold flow state (sequence step, suppression, cursors), never the master record. | Two masters drift. Several sources log leads only to a sheet, so nobody can see the account history before calling. |
| G-02 | **Look before you write, and write through one door.** Every company and contact write goes through one CRM guard ([C-01]). No flow creates records on its own. | Duplicates come from many writers, each with its own idea of a match key. |
| G-03 | **Spend credits last.** Free checks (filters, tier, cooldown, suppression, CRM lookup) run before any paid reveal or model call. | Credits spent on a customer or an opted out contact are waste and a compliance risk. |
| G-04 | **Never invent data.** No guessed emails, no made up titles, no figures the model "estimates". Missing stays missing and is labelled. | A guessed address bounces, burns the domain and contacts a person who never gave it out. |
| G-05 | **Decide in code, write in one place.** Branching logic lives in a Code node or a sub-workflow that can be tested with fixtures; the write is one node that applies the plan. A dry run is then one flag. | Logic spread across twenty If nodes cannot be tested and cannot be reviewed. |
| G-06 | **State lives outside the execution.** Anything that must be remembered across hours or days (sequence step, last touch, seen ids) is stored in a table or the CRM. No execution waits for days. | A waiting execution cannot hear a reply, survives no restart and cannot be changed. |
| G-07 | **Every flow fails loudly and is watched for silence.** Errors go to one error workflow ([E-10]); a daily digest alerts on zero ([M-01]); a watchdog alerts on flows that stopped running ([E-11]). | The worst failures throw nothing: a renamed field, an expired token that returns empty, a disabled schedule. |
| G-08 | **The model writes and classifies; code counts and decides.** Scores, tiers, dates and CRM writes come from deterministic code. Models produce text, labels and extractions, inside a schema, behind a confidence gate ([A-01] to [A-06]). | Model numbers are not reproducible and cannot be audited. |
| G-09 | **One owner per job.** A job such as enrichment, the CRM write or scoring exists once, as a sub-workflow other flows call. | Copies diverge; the Zie619 collection holds 277 duplicate files inside itself. |
| G-10 | **People own judgment calls.** Low confidence, a handoff, an escalation or anything irreversible goes to a named person with the context attached. | Automating the wrong stop loses deals quietly. |
| G-11 | **Every touch respects the person.** Legal basis, opt out, suppression and send limits are checked by the flow, not remembered by a rep ([O-08], [C-06]). | Outbound law (GDPR, UWG in Germany, CAN-SPAM, PECR) applies to automated sends exactly as to manual ones. |
| G-12 | **Measure every decision.** Each run records what it decided and why (a ledger row, a CRM note, a log line). Reports are computed from that record. | Without it nobody can tell a bad provider from a bad ICP. |

## Precedence

When two instructions collide, the higher one wins:

1. Law, consent and the safety rules G-04, G-11
2. The user's explicit words for this flow
3. The team's own decisions (`PLAYBOOK.md` in their repo, see [16-learning](16-learning.md))
4. Module rules in this Atlas
5. Defaults in the Atlas flows
6. Catalog facts (what a source workflow happens to do)

A catalog workflow is evidence of what is possible, never a direction. It wins nothing on its own.

[C-01]: 05-crm-hygiene.md
[C-06]: 05-crm-hygiene.md
[E-10]: 13-n8n-engineering.md
[E-11]: 13-n8n-engineering.md
[M-01]: 11-reporting.md
[A-01]: 12-ai-in-flows.md
[A-06]: 12-ai-in-flows.md
[O-08]: 07-outbound.md
