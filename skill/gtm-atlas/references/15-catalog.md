# 15 Using the catalog

`catalog/` holds facts about the source collections. It is for looking things up, never a direction ([precedence](01-principles.md#precedence)).

| File | What it is |
|---|---|
| `catalog/patterns.json` and `catalog/PATTERNS.md` | 31 distinct GTM jobs (30 found in the sources, P31 added from practice). Per job: the owning module, the Atlas flow (or planned), the best source workflows to read with the reason, and the overlapping versions that add nothing new. |
| `catalog/source_workflows.csv` | All 2,426 workflow files from the five workflow sources, with GTM stage tags (keyword based), GTM nodes used, linter errors, and how many files elsewhere share the name. |
| `catalog/SOURCES.md` | What each source is, its license, how the Atlas uses it, and the overlap between sources. |
| `catalog/stats.json` | The counts behind the README. |

How to use it when building a new flow:

1. Find the job in `PATTERNS.md`. If an Atlas flow exists, start there.
2. Read the `best` references for ideas the Atlas flow lacks. Check their linter result in the CSV first.
3. Bring an idea in only through its owning module: add or change a rule there, then the flow.
4. Never copy a source workflow into `flows/`. Atlas flows are built by `tools/build_flows.py` and tested.

Stage tags in the CSV are keyword matches on names and notes. They show where a topic appears, not how well it is done.
