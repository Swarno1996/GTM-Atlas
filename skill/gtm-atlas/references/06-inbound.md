# 06 Inbound: speed to lead and routing

Patterns: P13 speed to lead (flow GTM-05), P11 routing and SLA, P14 conversational qualification (reference).

| ID | Rule |
|---|---|
| I-01 | Guard the payload at the door. Normalize field names from every form, ad and chat source into one shape; reject a lead without a valid email and a company domain with HTTP 400 and the missing fields. Never let empty values travel downstream. |
| I-02 | Answer the caller at once (202), then work. Use a webhook in `responseNode` mode with Respond to Webhook right after the guard; enrichment and CRM writes happen after the response. |
| I-03 | Authenticate every webhook: header auth at minimum, an HMAC signature over the raw body with a timestamp window when the sender signs (P30). |
| I-04 | Tier by intent and fit: hot needs a hot intent (demo, pricing, trial) plus fit; warm has one of them; free mail domains are cold. |
| I-05 | Every hot and warm lead gets an owner and a dated task with an SLA (default 15 minutes hot, 4 hours warm). The alert carries the reason and the due time. |
| I-06 | Route to the existing owner first; round robin only for new accounts, with a stable hash so a retry lands on the same rep. |
| I-07 | Dedupe resubmissions per lead per day; a second form on the same day updates the record, it does not page the rep again. |
| I-08 | Cold inbound is nurtured, not dropped: it is enrolled in a sequence with its own state ([O-01]). |
| I-09 | Chat and WhatsApp bots hand off the moment a person takes over the conversation, and say so to the lead; a bot never answers over a human (P14 reference). |

[O-01]: 07-outbound.md
