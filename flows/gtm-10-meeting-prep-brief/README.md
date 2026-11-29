# GTM-10 Meeting prep brief

Thirty to ninety minutes before an external meeting, the rep gets a short brief built from CRM facts. The model writes only from the facts it is given.

```mermaid
flowchart LR
    n0(["Every 30 minutes on weekdays"]):::trig
    n1["Config"]:::act
    n2["Upcoming meetings"]:::act
    n3[["External attendees"]]:::code
    n4["Only new attendees"]:::act
    n5["Find contact in CRM"]:::act
    n6[["Build context"]]:::code
    n7>"Write brief"]:::ai
    n8>"Model"]:::ai
    n9>"Brief schema"]:::ai
    n10[["Format for Slack"]]:::code
    n11["Send brief"]:::act
    n8 -.-> n7
    n9 -.-> n7
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
    n4 --> n5
    n5 --> n6
    n6 --> n7
    n7 --> n10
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

1. Create Google Calendar, HubSpot, OpenAI and Slack credentials.
2. Set own_domains (your email domains) and slack_channel in Config.
3. Set this flow's error workflow to GTM-00 Error alerts (workflow settings).

## Needs

- Credentials: Google Calendar OAuth2, HubSpot private app token, OpenAI, Slack
- Data tables: none (schemas in [DATA_TABLES.md](../DATA_TABLES.md))
- Patterns: P21 in [PATTERNS.md](../../catalog/PATTERNS.md)

Import: n8n, Workflows, Import from file, choose `workflow.json` in this folder.
