# 04 Lists, enrichment and verification

Patterns: P05 list intake, P06 waterfall and P07 verification (flow GTM-03), P08 company records.

| ID | Rule |
|---|---|
| D-01 | Every list row keeps its source and date (which scrape, which export, which provider). Data without provenance cannot be suppressed or deleted on request. |
| D-02 | Normalize keys at the door: domain without scheme, `www.` and path; email lower case; company name without legal form (GmbH, AG, SE, KG, Ltd, Inc); phone in E.164. Matching uses only normalized keys ([C-02]). |
| D-03 | Preview before reveal. Use free search or preview endpoints to pick personas, then reveal only the people you will contact ([G-03]). |
| D-04 | Waterfall, not parallel: ask providers in a fixed order and stop at the first valid result. Per contact, record every attempt (provider, got email, got phone, error). |
| D-05 | A provider error is a miss, not a failure of the flow. Provider calls run with `onError: continueRegularOutput` and the normalizer records the error; the next provider is asked. |
| D-06 | Never guess an address. Pattern generation (`firstname.lastname@`) and model guesses are forbidden ([G-04]). No verified result means `email: null`. |
| D-07 | Verify before use. Emails pass a verifier (NeverBounce, ZeroBounce or the provider's own verified flag) before any send; `invalid` is dropped; `catch-all` is dropped by default (`accept_catch_all`). Phones pass a format check per country. |
| D-08 | Call lists need a phone. When `need_phone` is set, a contact without a valid phone is not callable and creates no SDR task. |
| D-09 | Count provider quality: valid, malformed and missing per provider per run. Reorder the waterfall from these numbers, not from sales calls with the vendor. |
| D-10 | Company facts come from authoritative sources where they exist (business registers, the company's own site) before data brokers. |
| D-11 | Cache reveals. A contact revealed last month is not revealed again; the CRM or a cache table is checked first. |
| D-12 | Honour provider compliance flags: a phone marked do not call by the provider is never used, and masked values are never stored. |

## Provider notes, checked against the vendor docs in Nov 2026

| Provider | n8n node | Atlas use |
|---|---|---|
| Hunter | native `Hunter` node, or HTTP with Query Auth `api_key` | email finder by name and domain |
| Prospeo | HTTP, Header Auth `X-KEY` | `POST /enrich-person` with `only_verified_email`; answer in `person.email` (`status: VERIFIED`) and `person.mobile` (masked until `revealed`) |
| Lusha | HTTP, Header Auth `api_key` | `GET /v2/person` (v2 is now marked legacy next to v3); answer in `contact.data.emailAddresses[]` and `contact.data.phoneNumbers[]`; skip numbers with `doNotCall: true` |
| Dropcontact | native node | asynchronous batch: submit, then poll; use in batch flows, not per lead |
| Cognism, Apollo, Clay | HTTP | Clay has no public table API: push to a Clay webhook and read back by webhook |
| NeverBounce | HTTP, Query Auth `key` | single check; results `valid`, `invalid`, `catchall`, `disposable`, `unknown` |

[C-02]: 05-crm-hygiene.md
[G-03]: 01-principles.md
[G-04]: 01-principles.md
