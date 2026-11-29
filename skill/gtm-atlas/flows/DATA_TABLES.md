# Data tables

Native n8n data tables hold flow state (rule [E-18](../references/13-n8n-engineering.md)). Create them in n8n (Overview, Data tables, Create) with these exact names and columns. The CRM stays the master record for people and accounts.

| Table | Columns (type) | Written by | Read by |
|---|---|---|---|
| `gtm_suppression` | key (string), kind (string), reason (string), added_at (date) | GTM-07, GTM-08, you | GTM-04, GTM-06 |
| `gtm_sequence_state` | contact_key (string), email (string), first_name (string), company (string), campaign (string), step (number), status (string), next_due_at (date), last_sent_at (date), thread_id (string), last_message_id (string), last_reply_category (string), owner_id (string), opener (string), proof_point (string), sender_name (string), updated_at (date) | GTM-05, GTM-06, GTM-07, your enrollment | GTM-06 |
| `gtm_competitors` | name (string), domain (string), active (boolean), last_snapshot_json (string), last_checked_at (date) | GTM-01, you | GTM-01 |
| `gtm_champions` | name (string), linkedin_url (string), last_company_domain (string), last_title (string), account_owner_id (string), active (boolean), checked_at (date), last_change (string), changed_at (date) | GTM-09, you | GTM-09 |
| `gtm_watch_accounts` | domain (string), name (string), ats (string: greenhouse, lever or ashby), board_token (string), active (boolean) | you | GTM-12 |
| `gtm_signals` | domain (string), type (string), date (date), note (string), url (string) | GTM-12 | your scoring run into GTM-02 |

Keys are lower case. Suppression keys are a domain (`firma.example`), an email (`ana@firma.example`) or a CRM id (`hubspot:901`).

`contact_key` in `gtm_sequence_state` is the lower case email. Status values: `active`, `replied`, `paused_review`, `stopped_unsubscribed`, `stopped_not_interested`, `stopped_suppressed`, `completed` ([O-02](../references/07-outbound.md)).
