# 05 CRM hygiene: the guard, dedupe and suppression

Patterns: P09 CRM guard and P10 suppression (flow GTM-04), P11 owner routing (with [06-inbound](06-inbound.md)).

| ID | Rule |
|---|---|
| C-01 | One CRM guard sub-workflow does every company and contact write (GTM-04). Callers pass `mode`, `company`, `contact`, optional `owner_id`, and get back the same answer shape: `action`, `reason`, `company_id`, `contact_id`, `contact_created`, `owner_id`. |
| C-02 | Dedupe keys, in order. Company: normalized domain, then normalized name. Contact before reveal: first and last name on the matched account. Contact after reveal: email. Contact in the CRM: the CRM id. |
| C-03 | Upsert contacts by email (`batch/upsert` with `idProperty: email` in HubSpot); search companies by domain and create only on a miss. Two runs of the same input change nothing the second time. |
| C-04 | Respect the stage. Outbound skips customers, evangelists and accounts with open deals (`hs_num_open_deals > 0`). Inbound never skips; it keeps the existing owner and flags the account. |
| C-05 | Never overwrite an owner. The existing contact or company owner wins; a new owner is set only on create. |
| C-06 | Suppression is a table, checked first and checked again after reveal. Keys: domain, email, and CRM id (`hubspot:<id>`). Sources: unsubscribes, do not call outcomes, legal requests, customers' own lists. Every key has a kind and a date. |
| C-07 | Write only the fields the next person needs: name, title, email, phone, source, owner, the reason for the touch. Personal data you do not need is data you must protect and delete. |
| C-08 | Every automated write leaves a trace on the record: a note or a property saying which flow, when and why ([G-12]). |
| C-09 | Associate what belongs together in the same run: contact to company, task to contact, note to contact. An orphan task is a task nobody sees. |
| C-10 | Treat CRM search lag as real: HubSpot search can trail a create by seconds. Within one run, keep the ids you created and pass them on; do not search for them again. |

## HubSpot facts used by the flows

- Object search: `POST /crm/v3/objects/{companies|contacts|deals|meetings}/search` with `filterGroups`, `properties`, `limit`; the response has `total` and `results`.
- Contact upsert: `POST /crm/v3/objects/contacts/batch/upsert` with `inputs: [{ idProperty: 'email', id, properties }]`.
- Default association: `PUT /crm/v4/objects/contacts/{id}/associations/default/companies/{companyId}`.
- Tasks and notes: `POST /crm/v3/objects/{tasks|notes}` with `associations`.
- Association type ids (`HUBSPOT_DEFINED`, checked against HubSpot's associations guide in Nov 2026): task to contact 204, task to company 192, task to deal 216; note to contact 202, note to company 190, note to deal 214; contact to company 279; deal to company 341 (5 for the primary company).
- Closed lost: a deal's `dealstage` equals the closed lost stage id of its pipeline (`closedlost` in the default pipeline; custom pipelines have their own ids, read them from `GET /crm/v3/pipelines/deals`). Search deals by `dealstage` and `hs_lastmodifieddate` to find new losses.
- Credential: a private app token (`hubspotAppToken` in n8n) with read and write scopes for the objects used.

[G-12]: 01-principles.md
