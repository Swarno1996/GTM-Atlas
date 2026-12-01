# 14 Defaults to question

What the source collections do by default, and the rule that replaces it. Nothing here is a new rule; each line points to its owner.

| Seen in the sources | Why it fails | Owner rule |
|---|---|---|
| An AI node guesses the email when providers find none (kevork GTM) | bounces, burns the domain, contacts someone who never gave the address | [D-06] |
| Follow-ups as a chain of Wait nodes of 2, 2 and 3 days (kevork GTM) | the reply classifier sets "stopped" in another branch, the waiting execution sends anyway | [O-01], [E-07] |
| Google Sheets as the CRM (kevork, josepino, many awesome templates) | no owner, no history, no dedupe | [G-01] |
| A model returns the lead score (several awesome qualification templates) | not reproducible, cannot be audited or tuned | [G-08], [S-07] |
| Placeholder API base `https://api.your-company.example` for CRM, LLM and messaging (several awesome inbound templates) | looks complete, runs nowhere; the real work is the adapter | [C-01] |
| Exports with connections stripped and nodes replaced by No Op and Stop and Error (the largest public collection: 2,059 of 2,061 fail the linter) | imports, shows nodes, does nothing | [E-01], [E-03] |
| One giant workflow with 85 nodes and 25 Merge nodes (vibe local market) | impossible to test or change one metric | [G-05], [E-22] |
| Webhooks without authentication | anyone can write to the CRM | [I-03], [E-06] |
| Agent node for a fixed three step job | cost, latency and unpredictability without a benefit | [A-07] |
| Digest sends "all good" every day, never alerts on zero | silent failures stay silent | [M-01] |

[D-06]: 04-lists-enrichment.md
[O-01]: 07-outbound.md
[E-07]: 13-n8n-engineering.md
[G-01]: 01-principles.md
[G-08]: 01-principles.md
[S-07]: 03-icp-scoring.md
[C-01]: 05-crm-hygiene.md
[E-01]: 13-n8n-engineering.md
[E-03]: 13-n8n-engineering.md
[G-05]: 01-principles.md
[E-22]: 13-n8n-engineering.md
[I-03]: 06-inbound.md
[E-06]: 13-n8n-engineering.md
[A-07]: 12-ai-in-flows.md
[M-01]: 11-reporting.md
