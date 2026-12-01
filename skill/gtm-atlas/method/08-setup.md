# Step 8. Setup: the right tool and the guardrails

**Pick the tool per job, not per fashion**

| Tool | Best for |
|---|---|
| CRM workflows (HubSpot, Salesforce flows) | simple rules inside the CRM: assign, set a field, create a task |
| n8n | flows across several systems with clear logic: enrichment, routing, sequences, write-backs; self-hostable |
| Langdock (or another governed AI workspace) | agents and assistants that people talk to, inside the company's model and data rules |
| Code (a small service) | heavy logic, testing and reuse, like the [prospecting engine](https://github.com/Swarno1996/gtm-prospecting-engine) that n8n and Langdock both call |

**Put the guardrails in place before the first flow**

- separate test and production, or at least a dry run flag in every flow
- service accounts and the smallest credential scope per flow; keys only in the tool's credential store
- the shared tables from [`flows/DATA_TABLES.md`](../flows/DATA_TABLES.md): suppression first
- the error workflow (GTM-00) and the silence watchdog (GTM-00b)
- naming: one prefix per flow, one owner per flow
- a record of what personal data each flow processes and why (your GDPR records)

**Done when** a test flow can run end to end and a deliberate failure reaches the alert channel.

Rules behind this step: [module 13](../references/13-n8n-engineering.md). Next: [step 9, build](09-build.md).
