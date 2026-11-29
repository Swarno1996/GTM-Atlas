# Flows

Fourteen importable n8n workflows. Build them with `python tools/build_flows.py`; never edit `workflow.json` by hand.

## Import order

1. Create the data tables in [DATA_TABLES.md](DATA_TABLES.md).
2. Import and publish GTM-00 Error alerts; choose it as the error workflow in every other flow.
3. Import and publish the sub-workflows GTM-02, GTM-03 and GTM-04 (n8n 2.x calls only published sub-workflows).
4. Import the rest, set Config values and credentials, then pick the sub-workflow ids on the Execute Workflow nodes.
5. Run each flow once by hand with test data before you activate it.

| Flow | What it does | Trigger |
|---|---|---|
| [GTM-00 Error alerts](gtm-00-error-alerts/README.md) | Every GTM flow points its error workflow here. | errorTrigger |
| [GTM-00b Silent workflow watch](gtm-00b-silent-workflow-watch/README.md) | Finds active flows that stopped running without failing. | scheduleTrigger |
| [GTM-01 Competitor brief](gtm-01-competitor-brief/README.md) | Weekly cited brief on each competitor, with what changed since last week first. | scheduleTrigger |
| [GTM-02 Score accounts](gtm-02-score-accounts/README.md) | Sub-workflow. | executeWorkflowTrigger |
| [GTM-03 Enrichment waterfall](gtm-03-enrichment-waterfall/README.md) | Sub-workflow. | executeWorkflowTrigger |
| [GTM-04 CRM guard (HubSpot)](gtm-04-crm-guard-hubspot/README.md) | Sub-workflow. | executeWorkflowTrigger |
| [GTM-05 Inbound speed to lead](gtm-05-inbound-speed-to-lead/README.md) | Website and form leads: guard the payload, answer the caller at once, dedupe, write the CRM through GTM-04, tier, and put a task with an SLA in front of the owner. | webhook |
| [GTM-06 Outbound sequence engine](gtm-06-outbound-sequence-engine/README.md) | Sends the next due step for every active contact. | scheduleTrigger |
| [GTM-07 Reply triage](gtm-07-reply-triage/README.md) | Classifies replies to outbound, then stops, snoozes, suppresses or hands off. | gmailTrigger |
| [GTM-08 Call outcome write-back](gtm-08-call-outcome-write-back/README.md) | Dialer webhook to CRM. | webhook |
| [GTM-09 Champion job change watch](gtm-09-champion-job-change-watch/README.md) | Weekly check of every champion's current employer. | scheduleTrigger |
| [GTM-10 Meeting prep brief](gtm-10-meeting-prep-brief/README.md) | Thirty to ninety minutes before an external meeting, the rep gets a short brief built from CRM facts. | scheduleTrigger |
| [GTM-11 Daily funnel digest](gtm-11-daily-funnel-digest/README.md) | Every weekday morning: new contacts, new deals and meetings in the last 24 hours. | scheduleTrigger |
| [GTM-12 Hiring signal watch](gtm-12-hiring-signal-watch/README.md) | Daily read of public job boards (Greenhouse, Lever, Ashby) for target accounts. | scheduleTrigger |

## How they connect

```mermaid
flowchart LR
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
    E(["GTM-00 errors + 00b watchdog"]) -.-> S06
```

Sub-workflows (parallelogram) are the single owners of scoring, enrichment and CRM writes. Tables (cylinder) carry state between flows.
