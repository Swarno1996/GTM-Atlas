# GTM-04 CRM guard (HubSpot)

Sub-workflow. The only place that writes companies and contacts. Suppression first, then lookup by domain and email, then create or update, never duplicate.

```mermaid
flowchart LR
    n0(["Start"]):::trig
    n1[("Check suppression")]:::store
    n2["Search company by domain"]:::act
    n3["Search contact by email"]:::act
    n4[["Plan writes"]]:::code
    n5{"Write?"}:::dec
    n6{"New company?"}:::dec
    n7["Create company"]:::act
    n8[["Company id"]]:::code
    n9["Upsert contact"]:::act
    n10["Associate contact and company"]:::act
    n11[["Result"]]:::code
    n12[["Skipped"]]:::code
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
    n4 --> n5
    n5 -->|yes| n6
    n5 -->|no| n12
    n6 -->|yes| n7
    n6 -->|no| n8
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

1. Create a HubSpot private app token credential (scopes: crm.objects.companies, crm.objects.contacts read and write).
2. Create data table gtm_suppression (see flows/DATA_TABLES.md).
3. Input per item: mode (outbound or inbound), company { name, domain }, contact { email, first_name, last_name, title, phone }, optional owner_id.

## Needs

- Credentials: HubSpot private app token
- Data tables: gtm_suppression (schemas in [DATA_TABLES.md](../DATA_TABLES.md))
- Patterns: P09, P10 in [PATTERNS.md](../../catalog/PATTERNS.md)

Import: n8n, Workflows, Import from file, choose `workflow.json` in this folder.
