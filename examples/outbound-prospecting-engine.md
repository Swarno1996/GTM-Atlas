# Worked example: an outbound prospecting engine for SDRs

How a build maps onto the ten steps. The engine is public as [gtm-prospecting-engine](https://github.com/Swarno1996/gtm-prospecting-engine), run from n8n or Langdock, for SDRs who are not engineers.

| Step | What this build needed | Where it shows up |
|---|---|---|
| 1 Import | general rules: look before you write, spend credits last, never guess data | [module 01](../modules/01-principles.md) |
| 2 Reference | B2B, DACH, outbound with an SDR team calling from a dialer; buying signals such as a company increasing HR spend | ICP and signal weights in `config/icp.yaml` |
| 3 Database | HubSpot as the source of truth: existing companies and contacts, open pipeline, active sequences, owners | the CRM lookup and suppression checks |
| 4 Knowledge | the qualification rules, the SDR segments and the call outcome definitions | tiering, routing per SDR, the Dialfire status map |
| 5 Interviews | the users are SDRs, not engineers: lists, context and tasks had to be ready where they already work | the call brief and the SDR info written onto each task |
| 6 Map | **automate** the CRM checks and list building; **integrate** HubSpot with Lusha, Cognism, Clay and Dialfire; **agent** for tiering and company research inside fixed steps; **keep human** the call itself | the order of the thirteen checks |
| 7 Outcomes | conversion from list to conversation; no credits spent on existing customers or contacts already in a sequence | the run ledger and the daily digest |
| 8 Setup | n8n for the flows, Langdock for the people-facing agents, a small tested service for the logic | `n8n/`, `langdock/`, `gtm/` |
| 9 Build | ICP and signal based lists, CRM check before reveal, suppression of active sequences, one HubSpot segment per SDR into Dialfire, call outcomes written back | the engine and its 31 tests |
| 10 Learn | companies and contacts with no activity for six months are enrolled again; call outcomes feed the next run | re-enrollment and the outcome write-back |

The same pattern now lives in the Atlas as GTM-02 (scoring), GTM-03 (enrichment), GTM-04 (the CRM guard) and GTM-08 (call outcomes), so the next team starts from there instead of from zero.
