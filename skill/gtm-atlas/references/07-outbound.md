# 07 Outbound: sequences, copy and deliverability

Patterns: P16 stateful sequence (flow GTM-06), P15 grounded first line, P17 sequencer handoff.

| ID | Rule |
|---|---|
| O-01 | A sequence is a state machine in a table: one row per contact with `step`, `status`, `next_due_at`, thread and message ids. A scheduled flow sends what is due and advances the row ([G-06]). |
| O-02 | Statuses are explicit: `active`, `replied`, `paused_review`, `stopped_unsubscribed`, `stopped_not_interested`, `stopped_suppressed`, `completed`. Only `active` rows send. |
| O-03 | Check suppression immediately before each send, not only at enrollment. |
| O-04 | Follow-ups reply in the first email's thread (Gmail reply by message id), so the recipient sees one conversation. |
| O-05 | Cap sends per run and per mailbox per day; send only in business hours of the recipient's time zone. New domains warm up first. |
| O-06 | Ground the first line in a fact about the prospect you can point to (their site, a job post, a signal with a date). No flattery, no invented familiarity. If there is no fact, use the plain template. |
| O-07 | Personalization is drafted by a model into fields of the state row (`opener`, `proof_point`), reviewed in bulk by a person for a new campaign, then used by the template. The send step never calls a model. |
| O-08 | Every message carries the sender's identity and a working opt out, and every opt out is honoured within one run. Document the legal basis per list and channel. Germany is the strict case: under UWG section 7, advertising email needs prior express consent from businesses as well as consumers (narrow exception for existing customers in section 7(3)); a cold call to a business needs at least presumed consent, which requires concrete facts suggesting interest in exactly this offer. A German list without consent goes to calls with a documented reason, not to GTM-06. Orientation only, not legal advice. |
| O-09 | When a dedicated sequencer is used (lemlist, Instantly, Smartlead, Apollo), n8n enrolls and listens; the sequencer sends. Never run two sequencers on one contact. |
| O-10 | Stop on any reply. A reply of any kind sets the row to `replied` or a review status until triage decides ([Y-03]). |

[G-06]: 01-principles.md
[Y-03]: 08-replies-meetings.md
