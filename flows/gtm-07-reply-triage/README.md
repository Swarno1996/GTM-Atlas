# GTM-07 Reply triage

Classifies replies to outbound, then stops, snoozes, suppresses or hands off. Auto replies are caught from headers before any model call; low confidence goes to a person.

```mermaid
flowchart LR
    n0(["Watch replies"]):::trig
    n1["Config"]:::act
    n2[["Clean reply"]]:::code
    n3{"Auto reply?"}:::dec
    n4>"Classify reply"]:::ai
    n5>"Model"]:::ai
    n6>"Reply schema"]:::ai
    n7[["Plan actions"]]:::code
    n8[("Update sequence state")]:::store
    n9{"Route action"}:::dec
    n10["Task for owner"]:::act
    n11["Tell the team"]:::act
    n12[("Add to suppression")]:::store
    n13["Ask a person"]:::act
    n5 -.-> n4
    n6 -.-> n4
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 -->|yes| n7
    n3 -->|no| n4
    n4 --> n7
    n7 --> n8
    n7 --> n9
    n9 -->|handoff| n10
    n9 -->|suppress| n12
    n9 -->|human_review| n13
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

1. Create a Gmail credential for the sending mailbox and an OpenAI credential.
2. Narrow the Gmail query in Watch replies to your outbound label if you use one.
3. Set min_confidence, snooze_days and slack_channel in Config.
4. Set this flow's error workflow to GTM-00 Error alerts (workflow settings).

## Needs

- Credentials: Gmail OAuth2, HubSpot private app token, OpenAI, Slack
- Data tables: gtm_sequence_state, gtm_suppression (schemas in [DATA_TABLES.md](../DATA_TABLES.md))
- Patterns: P18 in [PATTERNS.md](../../catalog/PATTERNS.md)

Import: n8n, Workflows, Import from file, choose `workflow.json` in this folder.
