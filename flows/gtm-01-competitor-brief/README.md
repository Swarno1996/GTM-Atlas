# GTM-01 Competitor brief

Weekly cited brief on each competitor, with what changed since last week first. Snapshots are kept, so change is measured, not guessed.

```mermaid
flowchart LR
    n0(["Every Monday 06:50"]):::trig
    n1["Config"]:::act
    n2[("Get competitors")]:::store
    n3["Research competitor"]:::act
    n4[["Parse and compare"]]:::code
    n5[("Save snapshot")]:::store
    n6[["Build brief"]]:::code
    n7["Send brief"]:::act
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
    n4 --> n5
    n4 --> n6
    n6 --> n7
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

1. Create data table gtm_competitors (see flows/DATA_TABLES.md) and add your competitors.
2. Create a Perplexity credential and pick it on Research competitor.
3. Set our_company, our_offer and brief_to in Config.
4. Set this flow's error workflow to GTM-00 Error alerts (workflow settings).

## Needs

- Credentials: Gmail OAuth2, Perplexity
- Data tables: gtm_competitors (schemas in [DATA_TABLES.md](../DATA_TABLES.md))
- Patterns: P01 in [PATTERNS.md](../../catalog/PATTERNS.md)

Import: n8n, Workflows, Import from file, choose `workflow.json` in this folder.
