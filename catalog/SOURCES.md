# Sources

What went into the Atlas, what each source is, and how it was used. Read on 29 Nov 2026 from the default branch of each repository.

| Source | Kind | License | Size | Used for |
|---|---|---|---|---|
| [n8n-io/n8n](https://github.com/n8n-io/n8n) | the platform | Sustainable Use License | 310 nodes in nodes-base | node catalog, current node versions, platform behaviour (sub-workflow output, publication, data tables), and the runtime the Atlas flows are tested on (n8n 2.49.8) |
| [enescingoz/awesome-n8n-templates](https://github.com/enescingoz/awesome-n8n-templates) | catalog of templates | CC BY 4.0 | 361 workflows, 120 touch GTM | reference implementations for 20 of the 30 patterns; 319 of 361 pass the Atlas linter and are stored, deduplicated, in Atlas Workflow Sea |
| [Zie619/n8n-workflows](https://github.com/Zie619/n8n-workflows) | catalog of exports | MIT | 2,061 workflows, 546 touch GTM | an index of ideas and integration pairs only: 2,059 of 2,061 files fail the linter, because connections were stripped or rewritten to injected error handler nodes and real nodes were replaced by No Op; 277 files are duplicates inside the collection |
| [kevorklepedjian1/N8N-GTM](https://github.com/kevorklepedjian1/N8N-GTM) | one end to end outbound flow | none stated | 1 workflow, 37 nodes | the shape of a full outbound engine (provider chain, verification, scoring, personalization, follow-ups, reply classification) and two lessons: never guess emails, never sequence with Wait nodes |
| [josepino/n8n-competitor-analysis](https://github.com/josepino/n8n-competitor-analysis) | one research flow | none stated | 1 workflow | the competitor brief pattern, extended in GTM-01 with stored snapshots and change detection |
| [the-vibe-marketers/local_market_research_n8n](https://github.com/the-vibe-marketers/local_market_research_n8n) | method plus two flows | none stated | 2 workflows, a blueprint | the local market metric set (review velocity, provider density, rating variance, hours gaps) |
| [eliasstravik/open-source-gtm](https://github.com/eliasstravik/open-source-gtm) | directory of open source GTM tools | CC0 | about 80 entries | the landscape around n8n: open CRMs, sequencers, analytics, agent skills; no workflows |
| [Swarno1996/gtm-prospecting-engine](https://github.com/Swarno1996/gtm-prospecting-engine) | tested Python engine plus n8n and Langdock layers | MIT | 7 flows, 31 tests | the CRM guard order of checks, signal decay, waterfall with phone validation, call outcome contract |
| [Swarno1996/gtm-actions-practice](https://github.com/Swarno1996/gtm-actions-practice) | inbound scoring on a GitHub Actions cron | MIT (added Nov 2026) | 2 scripts | intake guard, rule score with LLM second opinion, zero alert digest |

## Overlap between sources

- **awesome and Zie619** share 145 workflow names; both draw on the public n8n template library. Where both have a workflow, the awesome copy is the one that still works.
- **Inside Zie619**, 277 files repeat another file's name and node set.
- **Every flow source** covers notifications, a state store and some form of inbound capture; only the prospecting engine covers CRM lookup before create, suppression before spend and call outcomes; no source covers champion tracking.
- The full concept by source matrix is in [`atlas/sources/overlap.md`](../atlas/sources/overlap.md), drawn with [Atlas Mapper](https://github.com/Swarno1996/Atlas-Mapper); open [`atlas/sources/atlas.html`](../atlas/sources/atlas.html) to explore it. [`atlas/coverage/`](../atlas/coverage/) adds GTM-Atlas itself as a source and shows that every concept now has an owner.

## What was taken and what was not

No source workflow was copied into `flows/`. The Atlas flows are written from scratch by `tools/build_flows.py` and tested. From the sources the Atlas takes ideas and facts, credited in [PATTERNS.md](PATTERNS.md). Sources without a license are described and linked, never quoted at length; the Atlas Mapper output omits their text.
