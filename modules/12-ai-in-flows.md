# 12 AI in flows

Where models belong in a GTM flow, and how they are fenced in.

| ID | Rule |
|---|---|
| A-01 | Use a model for language: classify, extract, summarize, draft. Do not use it to score, count, date, route by number or decide a CRM write ([G-08]). |
| A-02 | Every model output has a schema (Structured Output Parser or JSON schema response format), a closed set of labels where labels apply, temperature 0 for classification and extraction. |
| A-03 | Every model step has a deterministic fallback and a confidence gate. Below the gate, a person decides. The fallback path is the default when no model key is configured. |
| A-04 | Give the model facts, not a mission. Prompts carry the data to use ("facts as JSON") and say what to do when a fact is missing. Research models must cite ([R-01]). |
| A-05 | Pick the smallest model that passes the test set: a small model for classification and extraction, a larger one for research and long drafts. Keep a small labelled set per prompt and rerun it when the prompt or model changes. |
| A-06 | Models never send. A model drafts into a field; a template or a person sends ([O-07]). |
| A-07 | Agents with tools are for open questions (research, a chat that must look things up). For a fixed pipeline, a chain with a parser is simpler, cheaper and testable. Of 361 awesome-n8n templates, about a third use the Agent node; most of those would be clearer as a chain. |
| A-08 | Keep model calls governed in one place: one credential, one workspace (for example Langdock or a company OpenAI org), so usage and data handling are visible. |
| A-09 | Strip personal data the task does not need before it reaches a model, and keep prompts and outputs out of logs that are kept longer than the CRM record. |

[G-08]: 01-principles.md
[R-01]: 02-research.md
[O-07]: 07-outbound.md
