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

- **awesome-n8n-templates:** The chat can be embedded into your website to enhance user experience / ## Use filters to create embeddings only for content that you want to include in your GenAI application / ## Run these two nodes if the "documents" table on Supabase and the "n8n_website_embedding_histories" table do not exist / ## Set this node to match the frequency of publishing and updating on your website / ## Retrieve documents from Supabase immediately after chat input to send metadata to OpenAI / ## Switch: - **If the document exists and has been updated:** delete rows and insert new embedding - **If it’s a new document:** insert embedding
- **Zie619-n8n-workflows:** NOTES: # Workflow 1 : Initial Embedding  ## Use this workflow to create the initial embedding for your WordPress website content   / # Workflow 2 : Upsert ## Use this workflow to upsert embeddings for documents stored in the Supabase vector table  / # Workflow 3 : Use this workflow to enable chat functionality with your website content.
- shared terms: chat, content, create, documents, embedding, embeddings

## 4. content-marketing

- **awesome-n8n-templates:** text=={{ $json.instruction }} | options={"systemPromptTemplate": "=You are a blog content writer who writes using the following article guidelines. Write a content piece as requested by the user. Output the body as Markdown. Do not include
- **Zie619-n8n-workflows:** text==Write a complete story of the provided company information in JSON. Use the following Company info to produce a story or a blog post. Make sure to incorporate all the provided company context.  Here' | options={"systemPromptTemplate": "You are an expert data formatter"}
- shared terms: blog, following, options, systemprompttemplate, text, write

## 5. reply-classification

- **awesome-n8n-templates:** text==Classify the [email_content] in one only of the following categories:   Categories=["Interested", "Out of office", "Unsubscribe", "Not interested", "Other"]   - Interested is when the reply is positi | promptType=define
- **Zie619-n8n-workflows:** options={"fallback": "other", "systemPromptTemplate": "=Please classify the text provided by the user into one of the following categories: {categories}, and use the provided formatting instructions below. Do
- shared terms: categories, classify, following, text

## 6. reply-classification

- **Zie619-n8n-workflows:** text==Classify the [email_content] in one only of the following categories:   Categories=["Interested", "Out of office", "Unsubscribe", "Not interested", "Other"]    - Interested is when the reply is posit | promptType=define
- **awesome-n8n-templates:** options={"fallback": "other", "systemPromptTemplate": "=Please classify the text provided by the user into one of the following categories: {categories}, and use the provided formatting instructions below. Do
- shared terms: categories, classify, following, text

## 7. reply-classification

- **awesome-n8n-templates:** text==Classify the [email_content] in one only of the following categories:   Categories=["Interested", "Out of office", "Unsubscribe", "Not interested", "Other"]   - Interested is when the reply is positi | promptType=define
- **Zie619-n8n-workflows:** options={"fallback": "other", "systemPromptTemplate": "Please classify the text provided by the user into one of the following categories: {categories}, and use the provided formatting instructions below. Don
- shared terms: categories, classify, following, text

## 8. state-store

- **awesome-n8n-templates:** - Create if not Exist (airtable v2.1) -> Only what we need
- **Zie619-n8n-workflows:** - It Should exists (airtable v2.1) -> .
- shared terms: airtable, v2.1

## 9. state-store

- **Zie619-n8n-workflows:** - Create if not Exist (airtable v2.1) -> .
- **awesome-n8n-templates:** - It Should exists (airtable v2.1) -> Merge1
- shared terms: airtable, v2.1

## 10. state-store

- **Zie619-n8n-workflows:** - User Request STOP (airtable v2.1) -> .
- **awesome-n8n-templates:** - It Should exists (airtable v2.1) -> Merge1
- shared terms: airtable, v2.1

## 11. state-store

- **awesome-n8n-templates:** - User Request STOP (airtable v2.1) -> Send Confirmation
- **Zie619-n8n-workflows:** - It Should exists (airtable v2.1) -> .
- shared terms: airtable, v2.1

## 12. secrets-config

- **gtm-actions-practice:** if not os.environ.get("ANTHROPIC_API_KEY") or not text:
- **Zie619-n8n-workflows:** ### 🔑 Requirements: - You **must use your own OpenAI API key** from {{ $env.API_BASE_URL }} - C
- shared terms: api, key

## 13. secrets-config

- **gtm-actions-practice:** if not os.environ.get("ANTHROPIC_API_KEY") or not text:
- **Zie619-n8n-workflows:** An OpenAI API key is essential and must be properly configured to support data structuring and processing.
- shared terms: api, key

## 14. secrets-config

- **awesome-n8n-templates:** Save your API key securely in n8n credentials (do not use plain text).
- **Zie619-n8n-workflows:** ### 🔑 Requirements: - You **must use your own OpenAI API key** from {{ $env.API_BASE_URL }} - C
- shared terms: api, key

