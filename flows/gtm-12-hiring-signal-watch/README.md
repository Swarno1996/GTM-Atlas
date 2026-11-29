# GTM-12 Hiring signal watch

Daily read of public job boards (Greenhouse, Lever, Ashby) for target accounts. New roles that match your buyer personas become signals for GTM-02 scoring.

```mermaid
flowchart LR
    n0(["Every weekday 06:10"]):::trig
    n1["Config"]:::act
    n2[("Get watched accounts")]:::store
    n3["Read job board"]:::act
    n4[["Flatten and match"]]:::code
    n5["Only new jobs"]:::act
    n6[("Save signal")]:::store
    n7["Summarize"]:::act
    n8["Post signals"]:::act
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
    n4 --> n5
    n5 --> n6
    n6 --> n7
    n7 --> n8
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

1. Create data tables gtm_watch_accounts and gtm_signals (see flows/DATA_TABLES.md).
2. Set persona_regex to the roles that mean a buying window for you.
3. No API keys needed: these boards are public.
4. Set this flow's error workflow to GTM-00 Error alerts (workflow settings).

## Needs

- Credentials: Slack
- Data tables: gtm_signals, gtm_watch_accounts (schemas in [DATA_TABLES.md](../DATA_TABLES.md))
- Patterns: P03 in [PATTERNS.md](../../catalog/PATTERNS.md)

Import: n8n, Workflows, Import from file, choose `workflow.json` in this folder.
