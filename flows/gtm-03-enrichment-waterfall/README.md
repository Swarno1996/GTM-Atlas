# GTM-03 Enrichment waterfall

Sub-workflow. Asks providers in order and stops at the first verified result. No provider answer means no email: addresses are never guessed.

```mermaid
flowchart LR
    n0(["Start"]):::trig
    n1["Config"]:::act
    n2["Ask Hunter"]:::act
    n3[["Normalize Hunter"]]:::code
    n4{"Hunter found?"}:::dec
    n5["Ask Prospeo"]:::act
    n6[["Normalize Prospeo"]]:::code
    n7{"Prospeo found?"}:::dec
    n8["Ask Lusha"]:::act
    n9[["Normalize Lusha"]]:::code
    n10{"Lusha found?"}:::dec
    n11["Collect result"]:::act
    n12{"Has an email?"}:::dec
    n13["Verify with NeverBounce"]:::act
    n14[["Finalize"]]:::code
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
    n4 -->|yes| n11
    n4 -->|no| n5
    n5 --> n6
    n6 --> n7
    n7 -->|yes| n11
    n7 -->|no| n8
    n8 --> n9
    n9 --> n10
    n10 -->|yes| n11
    n10 -->|no| n11
    n11 --> n12
    n12 -->|yes| n13
    n12 -->|no| n14
    n13 --> n14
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

1. Create credentials: Hunter (Query Auth api_key), Prospeo (Header Auth X-KEY), Lusha (Header Auth api_key), NeverBounce (Query Auth key).
2. Reorder or remove providers by rewiring; each provider is one HTTP node plus one Normalize node.
3. Input per item: first_name, last_name, domain, optional linkedin_url, need_phone (true for call lists).

## Needs

- Credentials: Header Auth, Query Auth
- Data tables: none (schemas in [DATA_TABLES.md](../DATA_TABLES.md))
- Patterns: P06, P07 in [PATTERNS.md](../../catalog/PATTERNS.md)

Import: n8n, Workflows, Import from file, choose `workflow.json` in this folder.
