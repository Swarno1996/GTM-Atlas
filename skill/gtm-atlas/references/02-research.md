# 02 Research: competitors and markets

Patterns: P01 competitor brief (flow GTM-01), P02 local market scan (reference only).

| ID | Rule |
|---|---|
| R-01 | Research answers come with sources. Use a search grounded model (Perplexity sonar, or a search tool plus a model) and keep the citations next to each claim. An uncited claim is marked unknown. |
| R-02 | Keep snapshots and report the change. A brief that repeats last week's picture is not read. Store the last structured answer per competitor and lead with the fields that changed (GTM-01 `Parse and compare`). |
| R-03 | Ask for structure, not prose. A fixed schema (positioning, pricing, segments, launches, hiring focus, weaknesses, where we win) makes runs comparable and diffable. Prose goes in the email only. |
| R-04 | Compute market metrics in code before the model reads them. For local markets: review velocity over a fixed window, provider density per keyword, average rating and variance, opening hours gaps. The model then interprets numbers it did not make up (P02, from the vibe-marketers blueprint). |
| R-05 | Research feeds selling, so close the loop: a "where we win" field per competitor, and hiring and launch changes written as signals ([X-01]) when they matter to targeting. |
| R-06 | Weekly is enough for competitors; monthly for markets. Higher frequency costs credits and produces noise that trains people to ignore the brief. |

## Source notes

- josepino's competitor analysis is the cleanest starting point: Sheets list in, Perplexity per competitor, report out. It has no memory, so it cannot say what changed, and its report is written by a second model from the first model's text. GTM-01 keeps one structured answer and diffs it.
- The vibe-marketers local market flow is 85 nodes, mostly Merge nodes that recombine seven flattened views of one Apify dataset. Its value is the metric set (R-04), not the wiring. Rebuilt in the Atlas style it is one Code node per metric family and one table write.

[X-01]: 10-signals-expansion.md
