# Pattern registry

The pattern registry. One row per distinct GTM job. 'flow' is the GTM-Atlas implementation (null: planned). 'best' are the source workflows worth reading for that job, in order; 'also' are the overlapping versions that add nothing new. Paths are relative to a folder of clones named owner_repo. The licensed, working ones are stored by business function in Atlas Workflow Sea (https://github.com/Swarno1996/Atlas-Workflow-Sea); catalog/sea_index.csv lists them.

| ID | Stage | Job | Atlas flow | Owner module | Best references |
|---|---|---|---|---|---|
| P01 | Research | Competitor brief with change tracking | GTM-01 | [02-research](../modules/02-research.md) | `josepino_n8n-competitor-analysis` workflow: Perplexity per competitor into Sheets and a Gemini report; no history, so it cannot say what changed |
| P02 | Research | Local market scan | planned | [02-research](../modules/02-research.md) | `the-vibe-marketers_local_market_research_n8n` LOCAL_MARKET_RESEARCH_sanitized: the only source that computes market metrics before the model runs: review velocity, provider density, rating variance, hours gaps |
| P03 | Signals | Hiring signal watch | GTM-12 | [10-signals-expansion](../modules/10-signals-expansion.md) | `enescingoz_awesome-n8n-templates` Watch competitor hiring across four ATS job boards: Remove Duplicates across executions, so only new roles are reported |
| P04 | ICP | ICP account scoring with signal decay | GTM-02 | [03-icp-scoring](../modules/03-icp-scoring.md) | `Swarno1996_gtm-prospecting-engine` icp: fit plus decaying signals, tier A unreachable on fit alone |
| P05 | Lists | Scraped or sourced list intake | planned | [04-lists-enrichment](../modules/04-lists-enrichment.md) | `enescingoz_awesome-n8n-templates` Extract source-backed company website metadata with Apify: keeps the source of every field |
| P06 | Enrichment | Enrichment waterfall | GTM-03 | [04-lists-enrichment](../modules/04-lists-enrichment.md) | `Swarno1996_gtm-prospecting-engine` waterfall: first valid email and first valid phone, per provider quality counts<br>`kevorklepedjian1_N8N-GTM` GTM: Prospeo, Hunter, Dropcontact in order; but ends in an AI guessed address, which the Atlas forbids |
| P07 | Enrichment | Contact verification gate | GTM-03 | [04-lists-enrichment](../modules/04-lists-enrichment.md) | `kevorklepedjian1_N8N-GTM` GTM: NeverBounce before any send |
| P08 | Enrichment | Company record enrichment | planned | [04-lists-enrichment](../modules/04-lists-enrichment.md) | `enescingoz_awesome-n8n-templates` Check a company in seven EU business registers from a form: official register data, same fields for every country |
| P09 | CRM | CRM guard: lookup before create, upsert | GTM-04 | [05-crm-hygiene](../modules/05-crm-hygiene.md) | `Swarno1996_gtm-prospecting-engine` prospect: domain then normalized name, contact by name before reveal and by email after |
| P10 | CRM | Suppression and consent gate | GTM-04 | [05-crm-hygiene](../modules/05-crm-hygiene.md) | `Swarno1996_gtm-prospecting-engine` suppression: checked before any credit is spent and again on the revealed email |
| P11 | CRM | Owner routing and SLA tasks | GTM-05 | [06-inbound](../modules/06-inbound.md) | `enescingoz_awesome-n8n-templates` B2B Demo Lead Rescue Desk - Enrich Score Route and Escalate: priority routing with an executive escalation |
| P12 | ICP | Deterministic score with an LLM second opinion | GTM-02 | [12-ai-in-flows](../modules/12-ai-in-flows.md) | `Swarno1996_gtm-actions-practice` enrich_leads: rule score always, LLM only when a key exists, rule score as fallback |
| P13 | Inbound | Speed to lead intake | GTM-05 | [06-inbound](../modules/06-inbound.md) | `enescingoz_awesome-n8n-templates` B2B Demo Lead Rescue Desk - Enrich Score Route and Escalate: normalizes inconsistent payloads and answers 400 on a missing contact<br>`enescingoz_awesome-n8n-templates` Score inbound leads with AI, reply by SMS or WhatsApp, book : 24 hour dedupe and a 60 second reply |
| P14 | Inbound | Conversational qualification with human handoff | planned | [06-inbound](../modules/06-inbound.md) | `enescingoz_awesome-n8n-templates` Qualify WhatsApp leads with an AI agent on the Meta Cloud AP: verifies the Meta signature, dedupes, and stops the bot when a person owns the chat |
| P15 | Outbound | Grounded first line | planned | [07-outbound](../modules/07-outbound.md) | `enescingoz_awesome-n8n-templates` Website-Grounded Cold Email Writer: writes from the prospect's own website, not from model memory |
| P16 | Outbound | Stateful multi step sequence | GTM-06 | [07-outbound](../modules/07-outbound.md) | `Swarno1996_gtm-prospecting-engine` call_outcome: next step scheduled from stored state, stops after three attempts |
| P17 | Outbound | Sequencer handoff | planned | [07-outbound](../modules/07-outbound.md) | `Zie619_n8n-workflows` 0295_Webhook_Dropcontact_Create_Webhook: Dropcontact, HubSpot and lemlist in one idea; the export itself is broken |
| P18 | Replies | Reply triage | GTM-07 | [08-replies-meetings](../modules/08-replies-meetings.md) | `enescingoz_awesome-n8n-templates` Classify lemlist replies using OpenAI and automate reply han: five categories including out of office, routed to unsubscribe, mark interested or Slack<br>`kevorklepedjian1_N8N-GTM` GTM: three categories with stop and snooze, but the waiting sequence never hears about it |
| P19 | Replies | Meeting booking and appointment qualification | planned | [08-replies-meetings](../modules/08-replies-meetings.md) | `enescingoz_awesome-n8n-templates` Qualifying Appointment Requests with AI & n8n Forms: qualifies before a slot is offered |
| P20 | Calls | Call outcome write-back | GTM-08 | [09-calls](../modules/09-calls.md) | `Swarno1996_gtm-prospecting-engine` 02_dialfire_call_outcome: contract guard that throws on an unknown status |
| P21 | Calls | Meeting prep brief | GTM-10 | [09-calls](../modules/09-calls.md) | `enescingoz_awesome-n8n-templates` Automate Sales Meeting Prep with AI & APIFY Sent To WhatsApp: attendee research plus last correspondence |
| P22 | Calls | Transcript to next steps | planned | [09-calls](../modules/09-calls.md) | `enescingoz_awesome-n8n-templates` Actioning Your Meeting Next Steps using Transcripts and AI: turns the transcript into calendar actions through tools |
| P23 | Expansion | Champion job change watch | GTM-09 | [10-signals-expansion](../modules/10-signals-expansion.md) | no source covers it; built from practice |
| P24 | Expansion | Account health and usage digest | planned | [10-signals-expansion](../modules/10-signals-expansion.md) | no source covers it; planned |
| P25 | Expansion | Feedback and review mining | planned | [10-signals-expansion](../modules/10-signals-expansion.md) | `enescingoz_awesome-n8n-templates` Scrape Trustpilot Reviews with DeepSeek, Analyze Sentiment w: public reviews to sentiment |
| P26 | Marketing | Content repurposing and social publishing | planned | [11-reporting](../modules/11-reporting.md) | `enescingoz_awesome-n8n-templates` Social Media Analysis and Automated Email Generation: analysis before generation |
| P27 | RevOps | Funnel digest with a zero alert | GTM-11 | [11-reporting](../modules/11-reporting.md) | `Swarno1996_gtm-actions-practice` daily_digest: ALERT when nothing was processed in 24 hours |
| P28 | Ops | Error workflow | GTM-00 | [13-n8n-engineering](../modules/13-n8n-engineering.md) | `Swarno1996_gtm-prospecting-engine` 04_error_alerts: one error workflow for every flow<br>`enescingoz_awesome-n8n-templates` n8n-failed-execution-doctor: diagnoses the failed node |
| P29 | Ops | Silent failure watch | GTM-00b | [13-n8n-engineering](../modules/13-n8n-engineering.md) | `enescingoz_awesome-n8n-templates` n8n Silent Workflow Check: active flows that stopped running |
| P30 | Ops | Webhook authenticity | GTM-05, GTM-08 | [13-n8n-engineering](../modules/13-n8n-engineering.md) | `enescingoz_awesome-n8n-templates` Signed Webhook HMAC Guard with Timestamp Window: HMAC over the raw body plus a replay window |
| P31 | Expansion | Closed lost re-engagement | planned | [10-signals-expansion](../modules/10-signals-expansion.md) | no source covers it; a first two-workflow design (enroll lost deals, recheck on a 90 then 30 day timer for hiring signals) was produced in the skill's blind test and is the starting point for GTM-13 |

## Overlapping versions

These cover the same job as a reference above and add nothing the Atlas needs.

- **P01 Competitor brief with change tracking**: `Zie619_n8n-workflows/workflows/Code/1759_Code_Filter_Monitor_Triggered.json (pricing monitor, export broken)`
- **P02 Local market scan**: `the-vibe-marketers_local_market_research_n8n/Local_Newsletter_creation_workflow_sanitized.json (content follow-on)`
- **P03 Hiring signal watch**: `enescingoz_awesome-n8n-templates/AI_Research_RAG_and_Data_Analysis/Hacker News Job Listing Scraper and Parser.json`
- **P04 ICP account scoring with signal decay**: `Swarno1996_gtm-actions-practice/scripts/enrich_leads.py (rule score with optional LLM second opinion)`
- **P05 Scraped or sourced list intake**: `the-vibe-marketers_local_market_research_n8n/LOCAL_MARKET_RESEARCH_sanitized.json (Google Maps via Apify)`
- **P06 Enrichment waterfall**: `Zie619_n8n-workflows/workflows/Webhook/0295_Webhook_Dropcontact_Create_Webhook.json`; `Zie619_n8n-workflows/workflows/Hubspot/0115_HubSpot_Clearbit_Update_Triggered.json`
- **P07 Contact verification gate**: `Zie619_n8n-workflows/workflows/Slack/1172_Slack_HubSpot_Send_Triggered.json (check for valid HubSpot email)`
- **P08 Company record enrichment**: `enescingoz_awesome-n8n-templates/Google_Drive_and_Google_Sheets/Enrich a Google Sheet of companies with EU business register data.json`
- **P09 CRM guard: lookup before create, upsert**: `enescingoz_awesome-n8n-templates/OpenAI_and_LLMs/Score inbound leads with AI, reply by SMS or WhatsApp, book calendar slots and alert sales.json (upsert against a placeholder API)`; `Zie619_n8n-workflows/workflows/Hubspot/1081_HubSpot_Automate_Triggered.json`
- **P10 Suppression and consent gate**: `enescingoz_awesome-n8n-templates/Gmail_and_Email_Automation/Classify lemlist replies using OpenAI and automate reply handling.json (unsubscribe in the sequencer)`
- **P11 Owner routing and SLA tasks**: `Swarno1996_gtm-prospecting-engine/gtm/routing.py (round robin, business day due dates)`
- **P12 Deterministic score with an LLM second opinion**: `enescingoz_awesome-n8n-templates/Google_Drive_and_Google_Sheets/Qualify new leads in Google Sheets via OpenAI_s GPT-4.json (LLM only, no fallback)`
- **P13 Speed to lead intake**: `enescingoz_awesome-n8n-templates/Google_Drive_and_Google_Sheets/Website leads to Google Sheets with Telegram alert and auto-reply (Italian).json`; `Zie619_n8n-workflows/workflows/Twilio/0354_Twilio_Typeform_Send_Triggered.json`
- **P14 Conversational qualification with human handoff**: `enescingoz_awesome-n8n-templates/WhatsApp/LeadBot 24h - AI WhatsApp Lead Qualification.json`; `enescingoz_awesome-n8n-templates/Airtable/vAssistant for Hubspot Chat using OpenAi and Airtable.json`
- **P15 Grounded first line**: `kevorklepedjian1_N8N-GTM/GTM.json (AI personalization)`; `enescingoz_awesome-n8n-templates/Gmail_and_Email_Automation/LeadPilot Lite - AI Cold Email Writer.json`
- **P16 Stateful multi step sequence**: `kevorklepedjian1_N8N-GTM/GTM.json (Wait chain of 2, 2 and 3 days inside one execution; a reply cannot stop it)`
- **P18 Reply triage**: `enescingoz_awesome-n8n-templates/Other_Integrations_and_Use_Cases/Qualify replies from Pipedrive persons with AI.json`
- **P19 Meeting booking and appointment qualification**: `enescingoz_awesome-n8n-templates/Other_Integrations_and_Use_Cases/Handling Appointment Leads and Follow-up With Twilio, Cal.com and AI.json`
- **P21 Meeting prep brief**: `Swarno1996_gtm-prospecting-engine/gtm/flows/call_brief.py`
- **P22 Transcript to next steps**: `enescingoz_awesome-n8n-templates/Other_Integrations_and_Use_Cases/Zoom AI Meeting Assistant creates mail summary, ClickUp tasks and follow-up call.json`; `enescingoz_awesome-n8n-templates/Airtable/AI Agent for project management and meetings with Airtable and Fireflies.json`
- **P25 Feedback and review mining**: `enescingoz_awesome-n8n-templates/OpenAI_and_LLMs/AI Customer feedback sentiment analysis.json`; `Zie619_n8n-workflows/workflows/Googlesheets/0004_GoogleSheets_Typeform_Automate_Triggered.json`
- **P26 Content repurposing and social publishing**: `about 220 content and social workflows across awesome and Zie619; out of the Atlas core, kept as a catalog`
- **P27 Funnel digest with a zero alert**: `Swarno1996_gtm-prospecting-engine/n8n/03_daily_funnel_digest.json`; `enescingoz_awesome-n8n-templates/AI_Research_RAG_and_Data_Analysis/Create a Google Analytics Data Report with AI and sent it to E-Mail and Telegram.json`
- **P29 Silent failure watch**: `enescingoz_awesome-n8n-templates/devops/Detect Empty Workflow Outputs with an Optional Keptick Receipt.json`
- **P30 Webhook authenticity**: `enescingoz_awesome-n8n-templates/WhatsApp/Qualify WhatsApp leads with an AI agent on the Meta Cloud API with handoff and follow-ups.json (Meta signature)`
