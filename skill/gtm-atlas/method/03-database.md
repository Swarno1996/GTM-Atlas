# Step 3. Database: a connected, healthy CRM

**Why.** Every GTM flow reads from and writes to the CRM. It is the database of the whole system (rule G-01). Automation on top of dirty data makes the mess faster: duplicates get more emails, wrong owners get more tasks.

**Do this**

1. **Connect.** Give the AI read access through your CRM's connector or API, with the smallest scope that works. Write access comes later, in step 8, for the flows that need it.
2. **Map.** Let the AI list the objects, the properties you use, the pipelines with their stage ids, and the owners. Correct it where it is wrong. This becomes `02-crm.md`.
3. **Check health.** Run the checks in `02-crm.md` (read only): duplicate companies by domain, contacts without a company, records without an owner, lifecycle stages that contradict open deals, missing required fields, activity that is never logged.
4. **Fix before you automate.** Agree on the fixes with the CRM owner. Merge duplicates by hand or with a reviewed list; never let a flow merge on its own (G-10).
5. **Keep it healthy.** Decide which fields every flow must fill, and add the daily digest (GTM-11) so silence and gaps show up.

**Done when** the health checks are within the thresholds you set, and every flow you plan knows which fields it reads and writes.

Rules behind this step: [module 05, CRM hygiene](../references/05-crm-hygiene.md). Next: [step 4, knowledge](04-knowledge.md).
