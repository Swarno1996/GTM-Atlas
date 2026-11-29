# 10 Signals and expansion

Patterns: P03 hiring signals (flow GTM-12), P23 champion job change (flow GTM-09), P24 account health (planned), P25 feedback mining (reference).

| ID | Rule |
|---|---|
| X-01 | A signal is a row: `domain`, `type`, `date`, `note`, `url`. Types come from the ICP config ([S-01]) so scoring can weigh them. |
| X-02 | Report only what is new. Use Remove Duplicates across executions with a stable key (`ats:board:job_id`), so a daily watch posts today's news, not the whole board. |
| X-03 | Prefer public structured sources: Greenhouse, Lever and Ashby job board APIs need no key and return JSON. |
| X-04 | Match signals to buyer personas with a configurable pattern; a backend role at a target is not a sales signal. |
| X-05 | A champion who moves is two events: an open door at the new company and a risk at the old account. Both go to the owner the same day. |
| X-06 | Check champions weekly through a person data provider by profile URL; store the last known employer and title and compare normalized domains, not names. |
| X-07 | Account health combines usage, support and commercial signals into a short list of accounts to act on, never a dashboard nobody opens (planned flow). |
| X-08 | Public reviews and feedback are mined for themes with counts and quotes kept short; themes go to product and CS, named complaints go to the account owner. |

[S-01]: 03-icp-scoring.md
