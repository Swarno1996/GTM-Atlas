# GTM-09 Champion job change watch

Weekly check of every champion's current employer. A move opens a door at the new company and flags a risk at the old account; both go to the owner.

```mermaid
flowchart LR
    n0(["Every Tuesday 06:30"]):::trig
    n1["Config"]:::act
    n2[("Get champions")]:::store
    n3["Look up person"]:::act
    n4[["Detect change"]]:::code
    n5[("Save check")]:::store
    n6{"Moved?"}:::dec
    n7["Find new company"]:::act
    n8[["Build alert"]]:::code
    n9["Task for owner"]:::act
    n10["Tell the owner channel"]:::act
    n11[("Record new employer")]:::store
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
    n4 --> n6
    n4 --> n5
    n6 -->|yes| n7
    n7 --> n8
    n8 --> n9
    n9 --> n10
    n10 --> n11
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

1. Create data table gtm_champions and fill it from your CRM (name, linkedin_url, last_company_domain, last_title, account_owner_id).
2. Create a Header Auth credential X-Api-Key for People Data Labs, or swap Look up person for your provider.
3. Create a HubSpot credential. Set slack_channel in Config.
4. Set this flow's error workflow to GTM-00 Error alerts (workflow settings).

## Needs

- Credentials: Header Auth, HubSpot private app token, Slack
- Data tables: gtm_champions (schemas in [DATA_TABLES.md](../DATA_TABLES.md))
- Patterns: P23 in [PATTERNS.md](../../catalog/PATTERNS.md)

Import: n8n, Workflows, Import from file, choose `workflow.json` in this folder.
