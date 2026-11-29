# GTM-00 Error alerts

Every GTM flow points its error workflow here. One readable Slack alert per failed execution.

```mermaid
flowchart LR
    n0(["On workflow error"]):::trig
    n1["Config"]:::act
    n2[["Format alert"]]:::code
    n3["Alert the channel"]:::act
    n0 --> n1
    n1 --> n2
    n2 --> n3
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

1. Create a Slack credential and pick it on Alert the channel.
2. Set slack_channel in Config.
3. In every other GTM flow: Settings, Error workflow, choose this one.

## Needs

- Credentials: Slack
- Data tables: none (schemas in [DATA_TABLES.md](../DATA_TABLES.md))
- Patterns: P28 in [PATTERNS.md](../../catalog/PATTERNS.md)

Import: n8n, Workflows, Import from file, choose `workflow.json` in this folder.
