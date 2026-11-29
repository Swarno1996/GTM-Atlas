# GTM-00b Silent workflow watch

Finds active flows that stopped running without failing. Missing runs never reach an error workflow, so this checks them daily.

```mermaid
flowchart LR
    n0(["Every weekday 07:40"]):::trig
    n1["Config"]:::act
    n2["Get active workflows"]:::act
    n3["Get recent executions"]:::act
    n4[["Find silent workflows"]]:::code
    n5{"Any silent?"}:::dec
    n6["Alert the channel"]:::act
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
    n4 --> n5
    n5 -->|yes| n6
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

1. Create an n8n API key (Settings, n8n API) and a Header Auth credential X-N8N-API-KEY.
2. Set n8n_base_url and expected_hours_json in Config: workflow name to the longest normal gap in hours.
3. Set this flow's error workflow to GTM-00 Error alerts (workflow settings).

## Needs

- Credentials: Header Auth, Slack
- Data tables: none (schemas in [DATA_TABLES.md](../DATA_TABLES.md))
- Patterns: P29 in [PATTERNS.md](../../catalog/PATTERNS.md)

Import: n8n, Workflows, Import from file, choose `workflow.json` in this folder.
