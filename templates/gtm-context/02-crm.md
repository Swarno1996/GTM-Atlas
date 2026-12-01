# CRM map and health

## Map

| Object | Properties we use | Notes |
|---|---|---|
| Companies | domain, name, owner, lifecycle stage, industry, size | |
| Contacts | email, name, title, phone, owner, lead status | |
| Deals | pipeline, stage id, amount, close date, owner | |

| Pipeline | Stage | Stage id | Entry rule |
|---|---|---|---|
| | | | |

## Health checks (read only)

| Check | Today | Threshold | Owner of the fix |
|---|---|---|---|
| Companies sharing one normalized domain | | 0 | |
| Contacts without a company | | under 5 percent | |
| Records without an owner | | 0 for customers and open deals | |
| Lifecycle stage contradicts open deals | | 0 | |
| Required fields empty | | | |
| Activities not logged for calls and meetings | | | |

## Fields every flow must fill

| Field | Written by | Why |
|---|---|---|
| | | |
