# Step 1. Import: give your AI the Atlas

**Why.** An AI without context has to guess, and a guess in a CRM or a customer email is expensive. The Atlas gives it the rules that make GTM flows hold up, the patterns that already work, and a library to start from.

**Do this**

1. **Claude.** Install the skill: in Claude Code copy `skill/gtm-atlas` into `~/.claude/skills/`; in the Claude apps upload `skill/gtm-atlas.zip` as a skill. Then ask it something from step 9 and watch it follow the method.
2. **Other AI tools.** Add the files of `skill/gtm-atlas/` (SKILL.md, `references/`, `flows/`) as knowledge or project files, and paste SKILL.md as the instruction.
3. **The library.** Give the AI [Atlas Workflow Sea](https://github.com/Swarno1996/Atlas-Workflow-Sea) too, or at least its `index.json`, so it can look for a working workflow before it builds one.
4. **The context pack.** Copy [`templates/gtm-context/`](../templates/gtm-context/) into a private place of your own. Steps 2 to 10 fill it.

**Check.** Ask the AI: "Which rules decide where a lead score comes from?" It should answer with the rule that code counts and the model only writes (G-08), and point to the scoring flow GTM-02.

**You now have** an AI that knows the general craft. Next it needs to know you: [step 2](02-reference.md).
