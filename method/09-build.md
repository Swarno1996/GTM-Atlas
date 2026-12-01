# Step 9. Build: with the AI, then a pilot

**Give the AI a build brief**, one page from [`templates/gtm-context/07-build-brief.md`](../templates/gtm-context/07-build-brief.md): the outcome card, the tool from step 8, and links to the context files it needs. Then ask: "Build this with the GTM-Atlas skill."

**The skill then works in this order**

1. reads your context pack and playbook
2. searches Atlas Workflow Sea and the Atlas flows for the closest working workflow
3. writes the plan in five lines: trigger, config, steps with the free checks first, where state lives, every write and its failure path
4. builds the workflow or agent, with the logic in testable code
5. lints it, and gives you test data and the expected dry run output

**Then**

1. **Dry run** with test data; compare with the expected output.
2. **Review** with one future user. Can they understand what it does from the README?
3. **Pilot** with a small group for two to four weeks, watching the outcome metric.
4. **Write a one page guide** for users: what it does for them, what they still do, who to ask.
5. **Hand over**: owner, alert channel, and where the README lives.

**Done when** the pilot users work with it without the builder in the room.

Next: [step 10, learn](10-learn.md).
