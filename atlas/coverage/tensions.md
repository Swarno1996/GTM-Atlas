# Tension candidates

Pairs of lines from different sources on the same concept where one prescribes and the other prohibits, with shared vocabulary. These are candidates found by pattern, not verdicts: read both, decide whether they truly disagree, and if so decide which rule holds.

## 1. reply-classification

- **awesome-n8n-templates:** options={"systemPromptTemplate": "Please classify the text provided by the user into one of the following categories: {categories}, and use the provided formatting instructions below. Don't explain, and only
- **Zie619-n8n-workflows:** options={"fallback": "other", "systemPromptTemplate": "Please classify the text provided by the user into one of the following categories: {categories}, and use the provided formatting instructions below. Don
- shared terms: below., categories, classify, don, following, formatting

## 2. reply-classification

- **awesome-n8n-templates:** options={"systemPromptTemplate": "Please classify the text provided by the user into one of the following categories: {categories}, and use the provided formatting instructions below. Don't explain, and only
- **Zie619-n8n-workflows:** options={"fallback": "other", "systemPromptTemplate": "=Please classify the text provided by the user into one of the following categories: {categories}, and use the provided formatting instructions below. Do
- shared terms: below., categories, classify, following, formatting, instructions

## 3. state-store

- **n8n-platform:** Webhook 2.3, Respond to Webhook 1.5, Schedule Trigger 1.4 (max), HTTP Request 4.5, Code 2, If 2.4, Switch 3.5, Filter 2.4, Merge 3.3, Set (Edit Fields) 3.5, Split in Batches (Loop Over Items) 3, Wait 1.2 (max), Remove Duplicates 2, Data Table 1.1, Error Trigger 1, Execute Workflow 1.4 (max), Stop and Error 1, Crypto 2, HubSpot 2.3, Slack 2.7, Google Sheets 4.7, Gmail 2.2.
- **GTM-Atlas:** The Atlas flows use Webhook 2, Respond to Webhook 1.1, Schedule 1.2, HTTP Request 4.2, Code 2, If 2.2, Switch 3.2, Set 3.4, Remove Duplicates 2, Data Table 1.1, Execute Workflow 1.1, Gmail 2.1, Slack 2.3, Basic LLM Chain 1.5, Structured Output Parser 1.2, OpenAI Chat Model 1.2.
- shared terms: code, data, duplicates, execute, gmail, http

## 4. state-store

- **awesome-n8n-templates:** The chat can be embedded into your website to enhance user experience / ## Use filters to create embeddings only for content that you want to include in your GenAI application / ## Run these two nodes if the "documents" table on Supabase and the "n8n_website_embedding_histories" table do not exist / ## Set this node to match the frequency of publishing and updating on your website / ## Retrieve documents from Supabase immediately after chat input to send metadata to OpenAI / ## Switch: - **If the document exists and has been updated:** delete rows and insert new embedding - **If it’s a new document:** insert embedding
- **Zie619-n8n-workflows:** NOTES: # Workflow 1 : Initial Embedding  ## Use this workflow to create the initial embedding for your WordPress website content   / # Workflow 2 : Upsert ## Use this workflow to upsert embeddings for documents stored in the Supabase vector table  / # Workflow 3 : Use this workflow to enable chat functionality with your website content.
- shared terms: chat, content, create, documents, embedding, embeddings

## 5. content-marketing

- **awesome-n8n-templates:** text=={{ $json.instruction }} | options={"systemPromptTemplate": "=You are a blog content writer who writes using the following article guidelines. Write a content piece as requested by the user. Output the body as Markdown. Do not include
- **Zie619-n8n-workflows:** text==Write a complete story of the provided company information in JSON. Use the following Company info to produce a story or a blog post. Make sure to incorporate all the provided company context.  Here' | options={"systemPromptTemplate": "You are an expert data formatter"}
- shared terms: blog, following, options, systemprompttemplate, text, write

## 6. reply-classification

- **awesome-n8n-templates:** text==Classify the [email_content] in one only of the following categories:   Categories=["Interested", "Out of office", "Unsubscribe", "Not interested", "Other"]   - Interested is when the reply is positi | promptType=define
- **Zie619-n8n-workflows:** options={"fallback": "other", "systemPromptTemplate": "=Please classify the text provided by the user into one of the following categories: {categories}, and use the provided formatting instructions below. Do
- shared terms: categories, classify, following, text

## 7. reply-classification

- **Zie619-n8n-workflows:** text==Classify the [email_content] in one only of the following categories:   Categories=["Interested", "Out of office", "Unsubscribe", "Not interested", "Other"]    - Interested is when the reply is posit | promptType=define
- **awesome-n8n-templates:** options={"fallback": "other", "systemPromptTemplate": "=Please classify the text provided by the user into one of the following categories: {categories}, and use the provided formatting instructions below. Do
- shared terms: categories, classify, following, text

## 8. reply-classification

- **awesome-n8n-templates:** text==Classify the [email_content] in one only of the following categories:   Categories=["Interested", "Out of office", "Unsubscribe", "Not interested", "Other"]   - Interested is when the reply is positi | promptType=define
- **Zie619-n8n-workflows:** options={"fallback": "other", "systemPromptTemplate": "Please classify the text provided by the user into one of the following categories: {categories}, and use the provided formatting instructions below. Don
- shared terms: categories, classify, following, text

## 9. state-store

- **awesome-n8n-templates:** - Create if not Exist (airtable v2.1) -> Only what we need
- **Zie619-n8n-workflows:** - It Should exists (airtable v2.1) -> .
- shared terms: airtable, v2.1

## 10. state-store

- **Zie619-n8n-workflows:** - Create if not Exist (airtable v2.1) -> .
- **awesome-n8n-templates:** - It Should exists (airtable v2.1) -> Merge1
- shared terms: airtable, v2.1

## 11. state-store

- **Zie619-n8n-workflows:** - User Request STOP (airtable v2.1) -> .
- **awesome-n8n-templates:** - It Should exists (airtable v2.1) -> Merge1
- shared terms: airtable, v2.1

## 12. state-store

- **awesome-n8n-templates:** - User Request STOP (airtable v2.1) -> Send Confirmation
- **Zie619-n8n-workflows:** - It Should exists (airtable v2.1) -> .
- shared terms: airtable, v2.1

## 13. secrets-config

- **gtm-actions-practice:** if not os.environ.get("ANTHROPIC_API_KEY") or not text:
- **Zie619-n8n-workflows:** ### 🔑 Requirements: - You **must use your own OpenAI API key** from {{ $env.API_BASE_URL }} - C
- shared terms: api, key

## 14. secrets-config

- **gtm-actions-practice:** if not os.environ.get("ANTHROPIC_API_KEY") or not text:
- **Zie619-n8n-workflows:** An OpenAI API key is essential and must be properly configured to support data structuring and processing.
- shared terms: api, key

## 15. secrets-config

- **awesome-n8n-templates:** Save your API key securely in n8n credentials (do not use plain text).
- **Zie619-n8n-workflows:** ### 🔑 Requirements: - You **must use your own OpenAI API key** from {{ $env.API_BASE_URL }} - C
- shared terms: api, key

