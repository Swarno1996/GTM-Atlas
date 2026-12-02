# Step 9. Build: with the AI, then a pilot

**Give the AI a build brief**, one page from [`templates/gtm-context/07-build-brief.md`](../templates/gtm-context/07-build-brief.md): the outcome card, the tool from step 8, and links to the context files it needs. Then ask: "Build this with the GTM-Atlas skill."

**The skill then works in this order**

1. reads your context pack and playbook
2. searches Atlas Workflow Sea and the Atlas flows for the closest working workflow
3. writes the plan in five lines: trigger, config, steps with the free checks first, where state lives, every write and its failure path
4. builds the workflow or agent, with the logic in testable code
5. lints it, and gives you test data and the expected dry run output

**Then**

1. **Dedupe the CRM data and make sure there is no overlap.** Merge the duplicate companies and contacts the flow will touch, and check that no other flow, CRM workflow or tool already does the same job. Two systems writing the same records is how duplicates come back.
2. **Dry run** with test data; compare with the expected output.
3. **Test small.** Set the accuracy bar first (higher where the flow writes to the CRM or reaches customers), then run 25 to 50 real records and read every output by hand. Fix and rerun until it passes.
4. **Review** with one future user. Can they understand what it does from the README?
5. **Name a champion** in each team that will use it: the person colleagues ask, who reports what goes wrong.
6. **Pilot** with a small group for two to four weeks, watching the outcome metric. Keep a person reviewing the outputs for the first weeks.
7. **Switch off the old manual step** the flow replaces, so people do not do the work twice and the numbers stay honest.
8. **Write a one page guide** for users: what it does for them, what they still do, who to ask.
9. **Hand over**: owner, version, alert channel, and where the README lives.

**Done when** the test sample passed the bar, the old step is off, and the pilot users work with it without the builder in the room.

Next: [step 10, learn](10-learn.md).
