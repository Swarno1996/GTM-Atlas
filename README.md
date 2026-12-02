<p align="center">
  <img src="assets/gtm-atlas-watershed.jpg" alt="GTM Atlas drawn as a hand-inked survey of a river system: signals fall as rain on three fells, run together at the ICP confluence, pass a toll-free weir, drop down an enrichment waterfall with one ledge per data provider, clear a guard lock and berth in the harbour of record, while sequence ships sail out and a red reply current comes back" width="100%" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2a2018?style=flat" alt="MIT" /></a>
  &nbsp;<img src="https://img.shields.io/badge/method-10%20steps-9a2a1c?style=flat" alt="10 step method" />
  &nbsp;<img src="https://img.shields.io/badge/n8n-2.49%20tested-2a2018?style=flat" alt="tested on n8n 2.49" />
  &nbsp;<img src="https://img.shields.io/badge/for-Claude%20and%20other%20AI-2a2018?style=flat" alt="for Claude and other AI tools" />
</p>

# GTM-Atlas

**Context for AI, so organizations can build their go-to-market functions with it and measure the result.**

Go-to-market covers how a company reaches, wins and keeps customers: marketing, sales and customer success, and the operations behind them. An AI asked to automate that work knows the tools, but not the craft that makes flows hold up, and nothing about the company it builds for. GTM-Atlas covers the first part with a skill your AI loads (the rules, the patterns, tested flows) and gives you a ten step method for the second part: your business, your CRM, your processes and your people, collected into a context pack the AI reads before it builds anything.

Its companion, **[Atlas Workflow Sea](https://github.com/Swarno1996/Atlas-Workflow-Sea)**, is the library: 332 n8n workflows, each checked to import into n8n 2.49.8 and pass the Atlas linter, and 3 Langdock specs, sorted by business function, for the AI to start from.

## The path

<p align="center">
  <img src="assets/gtm-atlas-route.jpg" alt="The method drawn as a hand-inked survey road with ten numbered stations: Import at a landing quay, Reference at a compass, Database at a well, Knowledge at an archive and Interviews at a village in the country of context; Map at a surveyor's table and Outcomes at a gauge on the ridge; Setup at a workshop, Build at a bridge and Learn at an observatory in the works. A red dashed road runs back from Learn to Interviews: the next flow starts with people again" width="100%" />
</p>

| | Step | In one line |
|---|---|---|
| 1 | [Import](method/01-import.md) | give your AI the skill, the repo and the library |
| 2 | [Reference](method/02-reference.md) | how the business sells; the goals, revenue by stage, and the leaks |
| 3 | [Database](method/03-database.md) | connect the CRM and get it healthy: it is the database of every flow |
| 4 | [Knowledge](method/04-knowledge.md) | collect the processes already written in Confluence and similar |
| 5 | [Interviews](method/05-interviews.md) | ask each role how they really work, then match every answer with the CRM data |
| 6 | [Map](method/06-map.md) | sort every task: automate, integrate, agent, assist, or keep human |
| 7 | [Outcomes](method/07-outcomes.md) | turn the best ideas into pilots with a baseline, a target and a cost; list what stays manual |
| 8 | [Setup](method/08-setup.md) | pick the right tool per job and put the guardrails in place |
| 9 | [Build](method/09-build.md) | dedupe the CRM, build with the AI, test small, pilot with champions, switch off the old step |
| 10 | [Learn](method/10-learn.md) | measure; scale, fix or cut; record corrections; keep every AI in sync |

Each step is a short read that ends with one file in your context pack. Templates: [`templates/gtm-context/`](templates/gtm-context/README.md). A real build mapped onto the ten steps: [the outbound prospecting engine](examples/outbound-prospecting-engine.md).

## Start in ten minutes

1. **Claude Code:** `git clone https://github.com/Swarno1996/GTM-Atlas && cp -r GTM-Atlas/skill/gtm-atlas ~/.claude/skills/`. **Claude apps:** upload `skill/gtm-atlas.zip` as a skill. **Other AI tools:** add the files in `skill/gtm-atlas/` as knowledge and paste `SKILL.md` as the instruction.
2. Copy `templates/gtm-context/` into a private place of your own.
3. Ask your AI: *"Let's start step 2 of the GTM-Atlas method for our company."*

## What the AI learns from this repo

| Shelf | What it is | Size |
|---|---|---|
| [Method](method/README.md) | the ten steps above | 10 short reads |
| [Rules](modules/) | how GTM flows hold up in production, one topic per module, one owner per rule | 16 modules, 133 rules |
| [Functions](docs/FUNCTIONS.md) | the GTM functions you can build, and whether each is built, a composition or a reference | 45 functions |
| [Flows](flows/README.md) | n8n workflows with unit tested logic for the core jobs: scoring, enrichment, CRM guard, inbound, sequences, replies, calls, signals | 14 flows |
| [Patterns](catalog/PATTERNS.md) | the distinct GTM jobs found in the survey, and the best public workflows for each | 31 patterns |
| [Skill](skill/gtm-atlas/SKILL.md) | the instructions your AI follows: context first, library second, plan, build, lint, learn | 1 skill |
| [Survey](docs/SURVEY.md) | what reading 2,426 public workflows taught, and the concept maps | 1 page |

The rules and flows cover the revenue path that marketing, sales and customer success share: research, targeting, inbound and outbound, the CRM, calls, signals, expansion and reporting. Content, social and campaign workflows for marketing are in [Atlas Workflow Sea](https://github.com/Swarno1996/Atlas-Workflow-Sea/blob/main/functions/marketing/README.md).

The [principles](modules/01-principles.md) in one breath: the CRM is the source of truth; look before you write; spend credits last; never invent data; decide in code and write in one place; keep state outside the execution; fail loudly and watch for silence; the model writes and classifies while code counts and decides; one owner per job; people own judgment calls; every touch respects the person; measure every decision.

## Tested

```bash
pip install -r requirements.txt
python tools/validate_workflow.py flows/*/workflow.json    # lint any n8n export
pytest                                                    # Code nodes, flow rules, knowledge integrity
N8N_BIN=/path/to/n8n python tests/e2e/run_e2e.py          # the flows in a real n8n against mock APIs
```

All 14 flows import into n8n 2.49.8 and their Code node logic is unit tested. Five of them (GTM-02, GTM-03, GTM-04, GTM-08, GTM-12) also run end to end in n8n against a local mock of the vendor APIs. None were run against your accounts: start every flow with test data.

## Contribute

Found a rule that holds beyond your company, or a workflow that works? Open a pull request here for rules and flows, or in [Atlas Workflow Sea](https://github.com/Swarno1996/Atlas-Workflow-Sea) for workflows. How: [module 16](modules/16-learning.md).

MIT licensed. Sources and credits: [SOURCES.md](catalog/SOURCES.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
