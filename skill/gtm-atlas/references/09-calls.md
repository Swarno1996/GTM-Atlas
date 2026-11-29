# 09 Calls: dialer, outcomes and prep

Patterns: P20 call outcome write-back (flow GTM-08), P21 meeting prep (flow GTM-10), P22 transcript to next steps (reference).

| ID | Rule |
|---|---|
| K-01 | Load the dialer only with callable contacts (valid phone, not suppressed, owner set) and exactly once per contact per campaign. |
| K-02 | Treat the dialer webhook as a contract: map vendor statuses to a closed outcome set (`meeting_booked`, `not_interested`, `no_answer`, `callback`, `wrong_number`, `do_not_call`) and throw on anything unknown, so the error workflow alerts instead of a silent wrong write. |
| K-03 | Ignore repeated call ids. Dialers retry webhooks. |
| K-04 | Every outcome writes a note, closes or creates the next task, and updates the lead status. `no_answer` retries on the next business day up to a maximum (default 3); `do_not_call` clears the phone and suppresses. |
| K-05 | A meeting brief is built from CRM facts and recent activity and sent 30 to 90 minutes before the meeting. The model writes only from the facts it is given and says what is missing. |
| K-06 | Internal meetings and resources (rooms) are dropped before anything is looked up. |
| K-07 | Transcripts become actions only through explicit tools (create event, create task) and with a person confirming anything sent to the customer. |

[G-05] applies throughout: the outcome logic is planned in one Code node and applied by one HTTP node, which is why a dry run is one flag in GTM-08.

[G-05]: 01-principles.md
