# GTM-06 Outbound sequence engine

Sends the next due step for every active contact. State lives in a data table, so replies, unsubscribes and suppressions stop the next send. No execution waits for days.

```mermaid
flowchart LR
    n0(["Hourly on weekdays 8 to 17"]):::trig
    n1["Config"]:::act
    n2[("Get suppression list")]:::store
    n3[("Get due contacts")]:::store
    n4[["Pick sends"]]:::code
    n5{"Action"}:::dec
    n6["Send first email"]:::act
    n7["Reply in thread"]:::act
    n8[["Advance state"]]:::code
    n9[("Save state")]:::store
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
    n4 --> n5
    n5 -->|send_first| n6
    n5 -->|send_followup| n7
    n5 -->|suppress| n8
    n5 -->|complete| n8
    n6 --> n8
    n8 --> n9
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

1. Create data tables gtm_sequence_state and gtm_suppression (see flows/DATA_TABLES.md).
2. Create a Gmail credential for the sending mailbox. Keep daily volume per mailbox low; max_sends_per_run is the brake.
3. Write your steps in steps_json. Placeholders are columns of gtm_sequence_state.
4. Set footer to your legal footer and opt out line.
5. Set this flow's error workflow to GTM-00 Error alerts (workflow settings).

## Needs

- Credentials: Gmail OAuth2
- Data tables: gtm_sequence_state, gtm_suppression (schemas in [DATA_TABLES.md](../DATA_TABLES.md))
- Patterns: P16, P10 in [PATTERNS.md](../../catalog/PATTERNS.md)

Import: n8n, Workflows, Import from file, choose `workflow.json` in this folder.
