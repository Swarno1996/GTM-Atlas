# GTM-08 Call outcome write-back

Dialer webhook to CRM. A contract guard throws on unknown statuses, repeated call ids are ignored, and every CRM write is planned in code and applied by one node.

```mermaid
flowchart LR
    n0(["Dialer webhook"]):::trig
    n1[["Map outcome"]]:::code
    n2["Reply 200"]:::act
    n3["Ignore repeated call ids"]:::act
    n4["Config"]:::act
    n5[["Plan CRM writes"]]:::code
    n6{"Live run?"}:::dec
    n7["Apply to HubSpot"]:::act
    n8{"Side effect"}:::dec
    n9["Meeting booked"]:::act
    n10[("Suppress contact")]:::store
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
    n4 --> n5
    n5 --> n6
    n6 -->|yes| n7
    n7 --> n8
    n8 -->|notify| n9
    n8 -->|suppress| n10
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

1. Create a Header Auth credential and configure your dialer webhook (Dialfire, Aircall, others) to send it.
2. Adapt the STATUS map in Map outcome to your campaign statuses.
3. Create a HubSpot credential and data table gtm_suppression.
4. Set dry_run to true for the first test calls.
5. Set this flow's error workflow to GTM-00 Error alerts (workflow settings).

## Needs

- Credentials: HubSpot private app token, Slack
- Data tables: gtm_suppression (schemas in [DATA_TABLES.md](../DATA_TABLES.md))
- Patterns: P20 in [PATTERNS.md](../../catalog/PATTERNS.md)

Import: n8n, Workflows, Import from file, choose `workflow.json` in this folder.
