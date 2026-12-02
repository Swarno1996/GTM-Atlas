# Step 10. Learn: measure, correct, and keep the AI in sync

**Measure.** Compare the outcome metric with the baseline every week of the pilot, in `08-results.md`. Numbers come from the CRM or the flow's own records (G-12), not from impressions.

**Decide.** At the end of the pilot make one of three calls, and write it in `08-results.md`:

- **scale** when the metric moved and the value is higher than the cost
- **fix** when it moved too little and you know why
- **cut** when it did not move. Switch it off instead of keeping it because it was built.

**Own.** Every flow in production has an owner, a version with a short note of what changed, and a retirement rule: the date or the condition (a new tool, a changed process, no runs for a month) on which it is reviewed and switched off if nobody needs it.

**Correct.** Every time a user or reviewer corrects a flow, write the correction as a rule in your `PLAYBOOK.md`: `L-07 (2026-12-01) Never call DACH prospects on Fridays after 14:00. Reason: connect rate under 4 percent in our data.` Your playbook outranks the Atlas rules for your organization.

**Sync.** Knowledge that stays in one chat is lost.

- update the context pack when the business changes (new segment, new stage, new tool)
- re-upload the context pack and playbook to the AI tools your teams use, so every assistant works from the same knowledge
- update the skill when the Atlas releases a new version

**Share.** When a playbook rule is true beyond your company, propose it to GTM-Atlas; when a workflow is general and works, add it to Atlas Workflow Sea. Shared knowledge lets every team's AI improve, and makes it easier for people to see why a flow does what it does.

**Then** go back to step 5 or 6 for the next flow. The second flow is faster: the context is already there.
