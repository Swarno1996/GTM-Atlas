# 08 Replies and meetings

Patterns: P18 reply triage (flow GTM-07), P19 booking and appointment qualification (reference).

| ID | Rule |
|---|---|
| Y-01 | Catch auto replies before any model: `Auto-Submitted`, `X-Autoreply`, `X-Autorespond` headers and out of office subjects in English and German. |
| Y-02 | Clean before classifying: strip quoted history (`On ... wrote:`, `Am ... schrieb`), signatures and footers; classify only the newest message. |
| Y-03 | Classify into a closed set with a confidence: `interested`, `question`, `referral`, `not_now`, `not_interested`, `unsubscribe`, `out_of_office`, `other`. Structured output, temperature 0 ([A-02]). |
| Y-04 | Map each category to one action: handoff (task plus alert), suppress, stop, snooze (`not_now` 60 days by default, out of office to the return date plus one day), human review. |
| Y-05 | Below the confidence gate (default 0.75) or `other`: pause the sequence and ask a person. Never auto stop on a guess. |
| Y-06 | An unsubscribe is written to suppression in the same run and stops every sequence for that address. |
| Y-07 | A referral creates a task to contact the named person; it does not enroll them automatically. |
| Y-08 | Offer meeting times only after qualification, from the owner's real calendar, and confirm by creating the event with both attendees (P19). |

[A-02]: 12-ai-in-flows.md
