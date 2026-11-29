# GTM-05 Inbound speed to lead

Website and form leads: guard the payload, answer the caller at once, dedupe, write the CRM through GTM-04, tier, and put a task with an SLA in front of the owner.

```mermaid
flowchart LR
    n0(["Lead webhook"]):::trig
    n1[["Normalize and guard"]]:::code
    n2{"Payload valid?"}:::dec
    n3["Reply 202 accepted"]:::act
    n4["Reply 400"]:::act
    n5["Once per lead per day"]:::act
    n6["Config"]:::act
    n7["Shape for CRM guard"]:::act
    n8[/"CRM guard"/]:::sub
    n9[["Tier and owner"]]:::code
    n10{"Route by tier"}:::dec
    n11["Task with SLA"]:::act
    n12["Alert owner channel"]:::act
    n13[("Enroll in nurture")]:::store
    n0 --> n1
    n1 --> n2
    n2 -->|yes| n3
    n2 -->|no| n4
    n3 --> n5
    n5 --> n6
    n6 --> n7
    n7 --> n8
    n8 --> n9
    n9 --> n10
    n10 -->|hot| n11
    n10 -->|warm| n11
    n10 -->|cold| n13
    n11 --> n12
    classDef trig fill:#efe5cf,stroke:#2a2018,color:#2a2018
    classDef dec fill:#fff8e8,stroke:#9a2a1c,color:#2a2018
    classDef code fill:#e6efe9,stroke:#2f5d50,color:#1d332c
    classDef store fill:#e9e4f2,stroke:#4b3d78,color:#2a2240
    classDef sub fill:#e3edf5,stroke:#2b4f6e,color:#1c3247
    classDef ai fill:#f6e7e1,stroke:#9a2a1c,color:#3d1a12
    classDef act fill:#ffffff,stroke:#6b5f50,color:#2a2018
```

Shapes: rounded = trigger, diamond = decision, double box = Code (tested in `tests/test_code_nodes.py`), cylinder = data table, parallelogram = sub-workflow call, flag = model step.

## Setup

1. Create a Header Auth credential for the webhook (your form sends it).
2. Import GTM-04 and set its id on CRM guard.
3. Set owner_ids (HubSpot owner ids, comma separated), hot_intents and slack_channel in Config.
4. Create data table gtm_sequence_state for the nurture branch.
5. Set this flow's error workflow to GTM-00 Error alerts (workflow settings).

## Needs

- Credentials: HubSpot private app token, Slack
- Data tables: gtm_sequence_state (schemas in [DATA_TABLES.md](../DATA_TABLES.md))
- Sub-workflows: 'CRM guard' (GTM-04 CRM guard (HubSpot)). Import and publish those first, then pick them on the Execute Workflow node.
- Patterns: P13, P11 in [PATTERNS.md](../../catalog/PATTERNS.md)

Import: n8n, Workflows, Import from file, choose `workflow.json` in this folder.
