# 16 Learning and contributing

The Atlas improves in two ways: a team's corrections become their own rules, and good new flows become Atlas flows.

## A team's own rules: PLAYBOOK.md

Keep a `PLAYBOOK.md` in your context pack (template: `templates/gtm-context/PLAYBOOK.md`, see [method step 10](../method/10-learn.md)). Each entry is a rule with its reason and the date it was confirmed:

```
- L-03 (2026-11-30) Never call on Fridays after 14:00 in DACH. Reason: connect rate under 4 percent in our data.
```

Playbook rules rank above module rules ([precedence](01-principles.md#precedence)) and below law and consent. When a playbook rule proves general, propose it as a module rule.

## Adding a flow to the Atlas

1. Name the job and check `catalog/PATTERNS.md`: extend an existing pattern rather than adding a second flow for the same job ([G-09]).
2. Write or change the rules in the owning module first.
3. Put Code node logic in `flows/code/*.js`, add the flow to `tools/build_flows.py`, build it.
4. Add fixture tests to `tests/test_code_nodes.py`; add an end to end case when the flow calls a sub-workflow or a vendor API.
5. Run `python tools/build_flows.py`, `python tools/validate_workflow.py flows/*/workflow.json`, `pytest`, and the e2e run if you have n8n locally.
6. Add the flow to the pattern registry and the flow table in the README.

[G-09]: 01-principles.md
