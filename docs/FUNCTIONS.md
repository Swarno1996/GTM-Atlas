# GTM functions you can build

Every go-to-market function the Atlas can produce today, grouped by motion. Each one is marked honestly:

| Mark | Meaning |
|---|---|
| **Built** | an Atlas flow exists, is tested with fixtures, and its core runs in n8n end to end or in unit tests |
| **Compose** | no single flow yet; chain the named Atlas flows and follow the named rules. The skill builds these on request |
| **Reference** | a working public workflow shows the job (see the [pattern registry](../catalog/PATTERNS.md)); an Atlas flow is planned |

For workflows beyond GTM (product, operations, engineering, AI building blocks, productivity), and for every working community workflow sorted by function, see **[Atlas Workflow Sea](https://github.com/Swarno1996/Atlas-Workflow-Sea)**. To decide which of these functions your organization should build first, follow the [method](../method/README.md).

```mermaid
mindmap
  root((GTM Atlas))
    Research
      Competitor brief
      Pricing change alert
      Local market scan
      Battlecard refresh
    Targeting
      Account scoring
      Territory lists
      Lookalike ICP
      TAM from registers
    Data
      Enrichment waterfall
      Email verification
      Call ready lists
      Data decay recheck
    CRM
      CRM guard
      Suppression and consent
      Duplicate report
      Owner routing
    Inbound
      Speed to lead
      Nurture enrollment
      Chat qualification
      Demo to meeting
    Outbound
      Sequence engine
      Signal triggered outbound
      Grounded first lines
      Sequencer handoff
      Closed lost win back
    Replies and meetings
      Reply triage
      Meeting prep
      Transcript to actions
      No show follow up
    Calls
      Outcome write back
      Dialer loading
      Callbacks
    Signals and expansion
      Hiring signals
      Champion moves
      Account health
      Review mining
    RevOps
      Funnel digest
      Provider quality
    Reliability
      Error alerts
      Silent flow watch
      Workflow linting
```

## Research

| Function | What it gives you | Status | How |
|---|---|---|---|
| Competitor brief with change tracking | a weekly cited brief per competitor, changes first | **Built** | [GTM-01](../flows/gtm-01-competitor-brief/README.md); R-01, R-02 |
| Pricing page change alert | a message when a competitor's public pricing changes | **Compose** | GTM-01 with the schema cut to `pricing`, run daily; R-02, R-06 |
| Local market scan | demand, saturation and review velocity per niche and city | **Reference** | P02; R-04 |
| Battlecard refresh | "where we win" per competitor, kept current in your doc tool | **Compose** | GTM-01 output written to a doc or CRM property; R-05, A-04 |
| Competitor hiring focus | which roles rivals hire for, as a strategy signal | **Built** | [GTM-12](../flows/gtm-12-hiring-signal-watch/README.md) pointed at competitors' boards; X-03, X-04 |

## Targeting and ICP

| Function | What it gives you | Status | How |
|---|---|---|---|
| Account scoring with signal decay | a ranked list with tier A, B, C or X and the reason | **Built** | [GTM-02](../flows/gtm-02-score-accounts/README.md); S-01 to S-06 |
| Territory target lists | scored accounts split per rep or region, stable across reruns | **Compose** | GTM-02, then the routing hash of GTM-05; I-06 |
| Lookalike ICP | ICP weights derived from your won accounts | **Compose** | export won deals, fit weights per industry, size and country into `icp_json`; S-01, S-09 |
| TAM from registers and scrapes | a sourced company universe with provenance | **Reference** | P05, P08; D-01, D-10 |

## Data and enrichment

| Function | What it gives you | Status | How |
|---|---|---|---|
| Enrichment waterfall | first verified email or phone from your providers, attempts recorded | **Built** | [GTM-03](../flows/gtm-03-enrichment-waterfall/README.md); D-04 to D-06 |
| Email verification gate | only `valid` addresses reach a send | **Built** | inside GTM-03; D-07 |
| Call ready lists | contacts with a valid phone that no provider flags do not call | **Built** | GTM-03 with `need_phone`; D-08, D-12 |
| Data decay recheck | re-verified contacts older than a set age | **Compose** | schedule, CRM search by `notes_last_updated`, GTM-03 per contact, GTM-04 to write; D-07, D-11 |

## CRM operations

| Function | What it gives you | Status | How |
|---|---|---|---|
| CRM guard | one door for company and contact writes: suppression, lookup, upsert | **Built** | [GTM-04](../flows/gtm-04-crm-guard-hubspot/README.md); C-01 to C-05 |
| Suppression and consent list | one table every flow checks before writing or sending | **Built** | `gtm_suppression` used by GTM-04, GTM-06, GTM-07, GTM-08; C-06 |
| Duplicate report | likely duplicate companies and contacts for a person to merge | **Compose** | CRM export, normalized keys, grouped report; C-02, G-10 |
| Owner routing | existing owner first, stable round robin for new accounts | **Built** | inside GTM-05; I-06, C-05 |

## Inbound

| Function | What it gives you | Status | How |
|---|---|---|---|
| Speed to lead | 202 to the form at once, CRM write, owner, task with an SLA, alert | **Built** | [GTM-05](../flows/gtm-05-inbound-speed-to-lead/README.md); I-01 to I-07 |
| Inbound nurture enrollment | cold inbound leads go into a sequence, not a void | **Built** | GTM-05 into GTM-06; I-08 |
| Chat and WhatsApp qualification | a bot that qualifies and hands off the moment a person takes over | **Reference** | P14; I-09 |
| Demo request to booked meeting | qualified requests get real slots from the owner's calendar | **Reference** | P19 after GTM-05; Y-08 |
| Signed webhooks | inbound payloads verified by HMAC and a time window | **Reference** | P30; I-03 |

## Outbound

| Function | What it gives you | Status | How |
|---|---|---|---|
| Sequence engine | multi step email with state in a table; replies stop the next send | **Built** | [GTM-06](../flows/gtm-06-outbound-sequence-engine/README.md); O-01 to O-05 |
| Signal triggered outbound | a new hiring signal becomes a scored, enriched, guarded, enrolled contact | **Compose** | GTM-12, GTM-02, GTM-03, GTM-04, GTM-06 (diagram below); G-03, O-08 |
| Grounded first lines | a drafted opener tied to a fact with a source, reviewed before use | **Reference** | P15; O-06, O-07 |
| Sequencer handoff | n8n enrolls in lemlist, Instantly or Smartlead and listens to events | **Reference** | P17; O-09 |
| Closed lost win back | lost deals rechecked for signals at 90 days, then every 30, at most three times | **Compose** | P31; X-10, E-25; a first design came out of the skill test |

## Replies and meetings

| Function | What it gives you | Status | How |
|---|---|---|---|
| Reply triage | every reply labelled and acted on; low confidence goes to a person | **Built** | [GTM-07](../flows/gtm-07-reply-triage/README.md); Y-01 to Y-07 |
| Out of office rescheduling | the next step moves to the return date | **Built** | inside GTM-07; Y-04 |
| Unsubscribe handling | suppression in the same run, every sequence stopped | **Built** | inside GTM-07; Y-06 |
| Meeting prep brief | a short brief from CRM facts before each external meeting | **Built** | [GTM-10](../flows/gtm-10-meeting-prep-brief/README.md); K-05, K-06 |
| Transcript to actions | next steps from a call transcript, confirmed by a person | **Reference** | P22; K-07 |
| No show follow up | a short sequence when a booked meeting did not happen | **Compose** | calendar event without attendance, enroll in GTM-06; O-01, O-10 |

## Calls

| Function | What it gives you | Status | How |
|---|---|---|---|
| Call outcome write back | dialer results become notes, tasks and statuses, with a contract guard | **Built** | [GTM-08](../flows/gtm-08-call-outcome-write-back/README.md); K-02 to K-04 |
| Callbacks and retries | retry next business day up to three times, callbacks at the asked time | **Built** | inside GTM-08; K-04 |
| Dialer loading | tier A, callable, unsuppressed contacts loaded once per campaign | **Reference** | [gtm-prospecting-engine](https://github.com/Swarno1996/gtm-prospecting-engine); K-01 |

## Signals and expansion

| Function | What it gives you | Status | How |
|---|---|---|---|
| Hiring signals | new sales roles at target accounts from public job boards | **Built** | [GTM-12](../flows/gtm-12-hiring-signal-watch/README.md); X-01 to X-04, X-09 |
| Champion job change | a moved champion becomes an open door and an account risk | **Built** | [GTM-09](../flows/gtm-09-champion-job-change-watch/README.md); X-05, X-06 |
| Account health list | a short list of accounts to act on from usage, support and commercial data | **Reference** | P24 planned; X-07 |
| Review and feedback mining | themes from public reviews and surveys, named complaints to the owner | **Reference** | P25; X-08 |

## RevOps and reliability

| Function | What it gives you | Status | How |
|---|---|---|---|
| Daily funnel digest | contacts, deals and meetings of the last 24 hours; zero is an alarm | **Built** | [GTM-11](../flows/gtm-11-daily-funnel-digest/README.md); M-01 to M-03 |
| Provider quality report | which provider found the valid emails and callable phones | **Compose** | the `attempts` of GTM-03 counted per provider; D-09, M-04 |
| Error alerts | one readable alert per failed execution of any flow | **Built** | [GTM-00](../flows/gtm-00-error-alerts/README.md); E-10 |
| Silent flow watch | active flows that stopped running | **Built** | [GTM-00b](../flows/gtm-00b-silent-workflow-watch/README.md); E-11 |
| Workflow linting | any n8n export checked against the Atlas rules | **Built** | `tools/validate_workflow.py`; E-01 to E-09 |

## The flagship composition: from signal to meeting

```mermaid
flowchart LR
    A(["GTM-12<br/>new sales role at a target"]) --> B[("gtm_signals")]
    B --> C[/"GTM-02 score<br/>fit plus fresh signal"/]
    C -->|tier A or B| D{{"free checks<br/>suppression, CRM account"}}
    D --> E[/"GTM-03 enrich<br/>verified email, phone"/]
    E --> F[/"GTM-04 guard<br/>create or update"/]
    F --> G[("gtm_sequence_state")]
    G --> H(["GTM-06 sequence"])
    H --> I(["GTM-07 reply triage"])
    I -->|interested| J["task for the owner"]
    J --> K(["GTM-10 meeting prep"])
```

Ask the skill for any **Compose** or **Reference** function by name ("build the signal triggered outbound flow"). It starts from these flows and rules, writes the plan first, then the workflow, and lints it.
