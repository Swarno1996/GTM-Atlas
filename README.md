<p align="center">
  <img src="assets/gtm-atlas-watershed.jpg" alt="GTM Atlas drawn as a hand-inked survey of a river system: signals fall as rain on three fells, run together at the ICP confluence, pass a toll-free weir, drop down an enrichment waterfall with one ledge per data provider, clear a guard lock and berth in the harbour of record, while sequence ships sail out and a red reply current comes back" width="100%" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2a2018?style=flat" alt="MIT" /></a>
  &nbsp;<img src="https://img.shields.io/badge/n8n-2.49%20tested-9a2a1c?style=flat" alt="tested on n8n 2.49" />
  &nbsp;<img src="https://img.shields.io/badge/flows-14-2a2018?style=flat" alt="14 flows" />
  &nbsp;<img src="https://img.shields.io/badge/patterns-31-2a2018?style=flat" alt="31 patterns" />
  &nbsp;<img src="https://img.shields.io/badge/functions-45-9a2a1c?style=flat" alt="45 GTM functions" />
  &nbsp;<img src="https://img.shields.io/badge/for-Claude-2a2018?style=flat" alt="with a Claude skill" />
</p>

**GTM-Atlas** is a reference for building go-to-market automation: the rules that make GTM flows work in production, fourteen tested n8n workflows that follow them, a map of what the public n8n collections already contain, and a Claude skill that builds new flows from all of it.

GTM workflow material is everywhere and agrees on little. Thousands of templates solve the same few jobs in different ways, many no longer run, and nobody says which way is right. The Atlas answers that question once per job, with a reason, and keeps one owner for every rule.

## What the survey found

Seven public repositories and the n8n platform source were read on 29 November 2026, plus two GTM repositories of my own. Every workflow file was parsed, linted and tagged.

| | |
|---|---|
| Workflow files read | 2,426 from five collections |
| Touch a GTM job | 670 |
| Distinct GTM jobs among them | 30, plus one no source covers, in the [pattern registry](catalog/PATTERNS.md) |
| Zie619/n8n-workflows | 2,058 of 2,061 files fail the linter: connections stripped or rewired to injected error handlers, models and agents replaced by No Op. Usable as an index of ideas, not as workflows. 277 duplicate files inside the collection. |
| awesome-n8n-templates | 322 of 361 pass. 145 workflow names also appear in Zie619; where both exist, this copy works. |
| Jobs nobody covered | champion job change tracking, account health; CRM lookup before create appeared only in my own prospecting engine |
| Common defaults that fail | AI-guessed email addresses, follow-ups as multi-day Wait chains, Google Sheets as the CRM, model-generated lead scores ([module 14](modules/14-defaults-to-question.md)) |

The concept map was drawn with [Atlas Mapper](https://github.com/Swarno1996/Atlas-Mapper). Explore it live: **[source map](https://swarno1996.github.io/GTM-Atlas/atlas/sources/atlas.html)** shows what each repository covers, **[coverage map](https://swarno1996.github.io/GTM-Atlas/atlas/coverage/atlas.html)** adds the Atlas itself and shows every concept with an owner. (Live once GitHub Pages is on; until then download `atlas/sources/atlas.html` and open it in a browser.) The same data as tables: [sources](atlas/sources/overlap.md), [coverage](atlas/coverage/overlap.md), [tensions between sources](atlas/sources/tensions.md).

## 45 GTM functions you can build

[docs/FUNCTIONS.md](docs/FUNCTIONS.md) lists every function the Atlas can produce, what it gives you and how: **Built** means a tested Atlas flow exists; **Compose** means chaining existing flows under named rules (the skill builds these on request); **Reference** means a working public workflow shows the job and an Atlas flow is planned.

| Motion | Functions | Built | Compose | Reference |
|---|---|---|---|---|
| Research | 5 | 2 | 2 | 1 |
| Targeting and ICP | 4 | 1 | 2 | 1 |
| Data and enrichment | 4 | 3 | 1 | 0 |
| CRM operations | 4 | 3 | 1 | 0 |
| Inbound | 5 | 2 | 0 | 3 |
| Outbound | 5 | 1 | 2 | 2 |
| Replies and meetings | 6 | 4 | 1 | 1 |
| Calls | 3 | 2 | 0 | 1 |
| Signals and expansion | 4 | 2 | 0 | 2 |
| RevOps and reliability | 5 | 4 | 1 | 0 |
| **All** | **45** | **24** | **10** | **11** |

## The journey and the flows

```mermaid
flowchart LR
    subgraph Signals
      P03["hiring boards<br/>GTM-12"]
      P23["champion moves<br/>GTM-09"]
      P01["competitors<br/>GTM-01"]
    end
    subgraph Qualify
      P04[/"score: fit + decaying signals<br/>GTM-02"/]
    end
    subgraph Data
      P06[/"enrichment waterfall<br/>+ verification<br/>GTM-03"/]
    end
    subgraph Record
      P09[/"CRM guard: suppression,<br/>lookup, upsert<br/>GTM-04"/]
      CRM[("CRM")]
    end
    subgraph Engage
      P13(["inbound speed to lead<br/>GTM-05"])
      P16(["sequence engine<br/>GTM-06"])
      P18(["reply triage<br/>GTM-07"])
      P20(["call outcomes<br/>GTM-08"])
      P21(["meeting prep<br/>GTM-10"])
    end
    subgraph Watch
      P27(["funnel digest<br/>GTM-11"])
      P28(["errors + silence<br/>GTM-00, 00b"])
    end
    P03 --> P04 --> P06 --> P09 --> CRM
    P13 --> P09
    CRM --> P16 --> P18
    P18 -->|stop, snooze, suppress| P16
    P20 --> CRM
    P23 --> CRM
    CRM --> P21
    CRM --> P27
    classDef sub fill:#e3edf5,stroke:#2b4f6e,color:#1c3247
    class P04,P06,P09 sub
```

| Flow | Job | Built around |
|---|---|---|
| [GTM-00](flows/gtm-00-error-alerts/README.md) Error alerts | one error workflow for every flow | [E-10](modules/13-n8n-engineering.md) |
| [GTM-00b](flows/gtm-00b-silent-workflow-watch/README.md) Silent workflow watch | active flows that stopped running | [E-11](modules/13-n8n-engineering.md) |
| [GTM-01](flows/gtm-01-competitor-brief/README.md) Competitor brief | weekly cited brief, change first | [R-02](modules/02-research.md) |
| [GTM-02](flows/gtm-02-score-accounts/README.md) Score accounts | fit plus signals with a 45 day half life | [S-03](modules/03-icp-scoring.md) |
| [GTM-03](flows/gtm-03-enrichment-waterfall/README.md) Enrichment waterfall | Hunter, Prospeo, Lusha, then NeverBounce; nothing guessed | [D-04](modules/04-lists-enrichment.md) |
| [GTM-04](flows/gtm-04-crm-guard-hubspot/README.md) CRM guard | the one door to HubSpot | [C-01](modules/05-crm-hygiene.md) |
| [GTM-05](flows/gtm-05-inbound-speed-to-lead/README.md) Inbound speed to lead | 202 at once, owner and SLA task | [I-02](modules/06-inbound.md) |
| [GTM-06](flows/gtm-06-outbound-sequence-engine/README.md) Outbound sequence engine | state in a table, replies stop the next send | [O-01](modules/07-outbound.md) |
| [GTM-07](flows/gtm-07-reply-triage/README.md) Reply triage | headers first, schema and confidence gate | [Y-03](modules/08-replies-meetings.md) |
| [GTM-08](flows/gtm-08-call-outcome-write-back/README.md) Call outcome write-back | contract guard, plan then apply | [K-02](modules/09-calls.md) |
| [GTM-09](flows/gtm-09-champion-job-change-watch/README.md) Champion job change watch | open door and account risk | [X-05](modules/10-signals-expansion.md) |
| [GTM-10](flows/gtm-10-meeting-prep-brief/README.md) Meeting prep brief | facts in, brief out | [K-05](modules/09-calls.md) |
| [GTM-11](flows/gtm-11-daily-funnel-digest/README.md) Daily funnel digest | zero is an alarm | [M-01](modules/11-reporting.md) |
| [GTM-12](flows/gtm-12-hiring-signal-watch/README.md) Hiring signal watch | public job boards, only what is new | [X-02](modules/10-signals-expansion.md) |

Each flow folder has a graph drawn from the workflow's own connections, the setup steps and the credentials it needs. [flows/README.md](flows/README.md) has the import order and how the flows feed each other.

## The knowledge

Every topic lives in one module. Other modules point to it and never restate it.

| | Module | Decides |
|---|---|---|
| 01 | [Principles](modules/01-principles.md) | twelve rules everything answers to, and the precedence ladder |
| 02 | [Research](modules/02-research.md) | competitor and market research with sources and change tracking |
| 03 | [ICP and scoring](modules/03-icp-scoring.md) | fit, signal decay, tiers, the LLM second opinion |
| 04 | [Lists and enrichment](modules/04-lists-enrichment.md) | provenance, normalized keys, waterfall, verification, provider facts |
| 05 | [CRM hygiene](modules/05-crm-hygiene.md) | the guard, dedupe keys, stages, owners, suppression, HubSpot facts |
| 06 | [Inbound](modules/06-inbound.md) | intake guard, respond first, tiering, routing, SLA |
| 07 | [Outbound](modules/07-outbound.md) | sequences as state machines, grounded copy, deliverability, consent |
| 08 | [Replies and meetings](modules/08-replies-meetings.md) | auto replies, classification, actions, human review |
| 09 | [Calls](modules/09-calls.md) | dialer loading, outcome contracts, meeting prep, transcripts |
| 10 | [Signals and expansion](modules/10-signals-expansion.md) | hiring signals, champion moves, account health, reviews |
| 11 | [Reporting](modules/11-reporting.md) | zero alerts, decision records, the marketing boundary |
| 12 | [AI in flows](modules/12-ai-in-flows.md) | where models belong and how they are fenced in |
| 13 | [n8n engineering](modules/13-n8n-engineering.md) | linter rules and the patterns that survive production |
| 14 | [Defaults to question](modules/14-defaults-to-question.md) | what the collections do by default, and the rule that replaces it |
| 15 | [Catalog](modules/15-catalog.md) | how to use the source catalog without copying it |
| 16 | [Learning](modules/16-learning.md) | your own playbook, and how to add a flow |

The short version, from [module 01](modules/01-principles.md): the CRM is the source of truth; look before you write and write through one door; spend credits last; never invent data; decide in code and write in one place; keep state outside the execution; fail loudly and watch for silence; the model writes and classifies while code counts and decides; one owner per job; people own judgment calls; every touch respects the person; measure every decision.

## Use it

**In n8n.** Follow the [import order](flows/README.md): data tables, the error workflow, the three sub-workflows (publish them), then the rest. Every flow is plain JSON built by `tools/build_flows.py`.

**With Claude.** The skill in [`skill/gtm-atlas`](skill/gtm-atlas/SKILL.md) turns a request such as "build me a flow that routes demo requests to the right AE within 15 minutes" into a flow that follows the Atlas, then lints it. Claude Code: `git clone https://github.com/Swarno1996/GTM-Atlas && cp -r GTM-Atlas/skill/gtm-atlas ~/.claude/skills/`. Claude apps: upload `skill/gtm-atlas.zip` as a skill in your Claude settings.

**As a reference.** Look up a job in the [pattern registry](catalog/PATTERNS.md), read its module, then the best source workflows listed there.

## Tested

```bash
pip install -r requirements.txt
python tools/build_flows.py --check            # committed flows match their source
python tools/render_docs.py --check            # generated docs are current
python tools/validate_workflow.py flows/*/workflow.json
pytest                                         # 70 tests: Code nodes with fixtures, flow rules, knowledge integrity
N8N_BIN=/path/to/n8n python tests/e2e/run_e2e.py   # real n8n against a local mock of the vendor APIs
```

The end to end run imports the flows into n8n 2.49.8, publishes the sub-workflows and executes scoring, the enrichment waterfall, the CRM guard, the hiring watch and the call outcome flow against a mock of Hunter, Prospeo, Lusha, NeverBounce, HubSpot, Greenhouse and Lever. It caught one real bug while this repository was built (rule [E-12](modules/13-n8n-engineering.md)). What it does not prove: the live vendor APIs with real keys, Gmail, Slack and the data table nodes, which need a running instance with accounts. Start each live flow with test data.

## Layout

```
docs/        FUNCTIONS.md: every GTM function you can build, and its status
modules/     the rules, one topic each
flows/       14 workflows, each with README and graph; code/ holds the Code node logic
catalog/     pattern registry, every source workflow with lint result, sources and licenses
atlas/       Atlas Mapper output: concept maps of the sources and of the coverage
skill/       the Claude skill
tools/       build, lint, render docs, rebuild the catalog
tests/       unit tests, the Code node harness, the end to end run
templates/   PLAYBOOK.md for your team's own rules
assets/      the plate and the script that draws it
```

## Credits

Built from reading [n8n-io/n8n](https://github.com/n8n-io/n8n), [enescingoz/awesome-n8n-templates](https://github.com/enescingoz/awesome-n8n-templates), [Zie619/n8n-workflows](https://github.com/Zie619/n8n-workflows), [kevorklepedjian1/N8N-GTM](https://github.com/kevorklepedjian1/N8N-GTM), [josepino/n8n-competitor-analysis](https://github.com/josepino/n8n-competitor-analysis), [the-vibe-marketers/local_market_research_n8n](https://github.com/the-vibe-marketers/local_market_research_n8n) and [eliasstravik/open-source-gtm](https://github.com/eliasstravik/open-source-gtm), and from the flows in [gtm-prospecting-engine](https://github.com/Swarno1996/gtm-prospecting-engine) and [gtm-actions-practice](https://github.com/Swarno1996/gtm-actions-practice). Nothing was copied from them; see [SOURCES.md](catalog/SOURCES.md) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). MIT licensed.
