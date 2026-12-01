# What the survey found

Every public n8n workflow collection worth reading was parsed, linted and tagged in November 2026, together with the n8n platform source.

| | |
|---|---|
| Workflow files read | 2,426 |
| Touch a GTM job | 670 |
| Still work as exported | 325 pass the linter; the largest collection had lost its connections in all but 2 of 2,061 files |
| After removing 7 duplicates | 318: 314 stored in [Atlas Workflow Sea](https://github.com/Swarno1996/Atlas-Workflow-Sea), 4 linked because their source has no license |
| Distinct GTM jobs among them | 30, plus one no source covers, in the [pattern registry](../catalog/PATTERNS.md) |
| Jobs nobody covered | champion job change tracking, account health, CRM lookup before create |
| Common defaults that fail | AI-guessed email addresses, follow-ups as multi-day Wait chains, Google Sheets as the CRM, model-generated lead scores ([module 14](../modules/14-defaults-to-question.md)) |

The concept map was drawn with [Atlas Mapper](https://github.com/Swarno1996/Atlas-Mapper). Explore it live: **[source map](https://swarno1996.github.io/GTM-Atlas/atlas/sources/atlas.html)** shows what each repository covers, **[coverage map](https://swarno1996.github.io/GTM-Atlas/atlas/coverage/atlas.html)** adds the Atlas itself and shows every concept with an owner. (Live once GitHub Pages is on; until then download `atlas/sources/atlas.html` and open it in a browser.) The same data as tables: [sources](../atlas/sources/overlap.md), [coverage](../atlas/coverage/overlap.md), [tensions between sources](../atlas/sources/tensions.md).

