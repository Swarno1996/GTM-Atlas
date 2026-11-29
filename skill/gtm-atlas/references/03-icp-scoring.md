# 03 ICP and scoring

Patterns: P04 account scoring (flow GTM-02), P12 deterministic score with an LLM second opinion.

| ID | Rule |
|---|---|
| S-01 | Write the ICP as data: industries with points, size bands with points, countries with points, hard filters, signal weights, tier thresholds. It lives in config (GTM-02 `icp_json`), so a weight change is a config change and a rerun, not a flow edit. |
| S-02 | Separate fit from timing. `total = w * fit + (1 - w) * signal`, both 0 to 100. Fit says "could buy", signals say "now". |
| S-03 | Signals decay. Each signal contributes `weight * 0.5 ^ (age_days / half_life_days)` and is dropped after a maximum age. Defaults: half life 45 days, maximum 180. |
| S-04 | Fit alone cannot reach tier A. Set the A threshold above the maximum fit contribution, so A always means fit plus a live reason to call. |
| S-05 | Hard filters exclude before scoring and say why (`excluded: country_out_of_scope`). An excluded account is tier X, not tier C, so it is never retried by accident. |
| S-06 | Every score carries its reasons: fit reasons and the top signal with its date. The SDR task shows them ([K-04]). |
| S-07 | An LLM may give a second opinion on fit from unstructured text (a homepage, a job post) as a bounded integer with a one sentence reason. The rule score stays the fallback and the default; disagreement between the two is logged, not hidden ([A-03]). |
| S-08 | Inbound tiers weigh intent over fit: a demo or pricing request from a fitting company is hot, a free mail domain is never hot ([I-04]). |
| S-09 | Re-score on every run from source data. Never store a score as truth; store the inputs and recompute. |

[K-04]: 09-calls.md
[A-03]: 12-ai-in-flows.md
[I-04]: 06-inbound.md
