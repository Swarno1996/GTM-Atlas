# Changelog

## 0.2.1 (2026-12-02)

- Plate II: the method drawn as a survey route, in place of the small diagram.
- Step 2 asks for the goals, revenue by stage and the leaks. Step 5 matches every interview answer with the CRM data. Step 7 adds the cost to run and a list of what stays manual. Step 9 dedupes the CRM and checks for overlapping flows, tests a sample of 25 to 50 records against an accuracy bar, names champions and switches off the old manual step. Step 10 ends each pilot with scale, fix or cut, and gives every flow an owner, a version and a retirement rule.
- Templates and the skill follow these steps.

## 0.2.0 (2026-12-01)

- The method: ten short steps from import to learning (`method/`), each ending with one file of the context pack.
- The context pack: fill in templates for the organization profile, CRM map and health, process inventory, role interviews, opportunity map, outcome cards, build briefs, results and the playbook (`templates/gtm-context/`).
- A worked example: the outbound prospecting engine through all ten steps.
- Atlas Workflow Sea as the companion library; its index ships in the skill (`references/sea_index.csv`).
- Skill: context first, library search before building, learning and sync.
- Linter: workflows without a name and the Function, Function Item and LangChain Code nodes are errors, because n8n 2.x refuses to import them.
- README shortened; the survey moved to `docs/SURVEY.md`.

## 0.1.0 (2026-11-29)

- Survey of seven public repositories, the n8n source and two GTM repositories: 2,426 workflow files parsed, linted and tagged; 30 distinct GTM jobs identified, P31 added from the skill test.
- Sixteen modules with one owner per rule; precedence ladder.
- Fourteen n8n flows built from tested Code node logic; 64 unit tests; end to end run on n8n 2.49.8 against a local mock of the vendor APIs.
- Pattern registry, source catalog, Atlas Mapper concept maps.
- Claude skill `gtm-atlas`.
