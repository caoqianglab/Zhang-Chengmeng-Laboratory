# Model connections and data handling

## Research tasks

The task menu contains five general tasks, eight [topic-specific prompts](Research-guide.md) and a custom entry. **Prepare prompt** opens an editable prompt with attachments cleared. Review a prior response using the task name, time and saved request associated with it. Preparing a search, opening a calculation or adding a finding makes no model request.

## Choose the destination

The assistant accepts an exact model identifier. Start the local server first or enter a provider credential for the current request. Local installations and model files are separate from the application.

| Option | Destination | Setup |
|---|---|---|
| Ollama | 127.0.0.1 port 11434, /api/chat | Load a local model and enter the installed tag. See the [chat endpoint](https://docs.ollama.com/api/chat). |
| LM Studio | 127.0.0.1 port 1234, /v1/chat/completions | Enable the local OpenAI-compatible server and use the loaded model ID. |
| DeepSeek | api.deepseek.com/chat/completions | Supply a valid API key and supported ID. The default alias deepseek-flash may change over time. See the [API guide](https://api-docs.deepseek.com/). |
| OpenAI | api.openai.com/v1/chat/completions | Use an account with API access and a model that supports [Chat Completions](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create). |
| OpenAI Responses | api.openai.com/v1/responses | Enter an ID supporting the Responses API. The request sets `store` to false. |
| Anthropic | api.anthropic.com/v1/messages | Uses the [Messages API](https://platform.claude.com/docs/en/api/messages/create) with an x-api-key header. |
| Gemini | generativelanguage.googleapis.com | Supply the model name without a `models/` prefix for [generateContent](https://ai.google.dev/api/generate-content). |
| Custom API | Enter the full URL | Choose the request protocol and authentication header. |

### Add a key

Select **Add API key**. Choose a provider and enter its model identifier. Choose **Apply connection** to prepare one request. For later requests, use the masked key field or reopen the connection panel. Check the destination and obtain permission before selecting **Run analysis**. Changing the provider clears the active credential. The project omits keys, custom templates and connection settings.

**Custom API** accepts an HTTPS endpoint including its request path. HTTP and unauthenticated connections are available on loopback. Use the specific model route if the API requires one. The optional `{model}` placeholder is replaced in the path. Only the `api-version` URL parameter is accepted. Put credentials in the key field. Choose Bearer, x-api-key, api-key, x-goog-api-key or a custom X- header. Verify the host carefully. Use a service your organization has approved.

The supported request formats are Chat Completions, Responses, Anthropic Messages, Gemini generateContent, Ollama Chat and Custom JSON. Custom JSON posts a single object. String values must include `{message}` and `{system}`. The model identifier is available as `{model}`. For a service that expects instructions and a prompt, the following is an example.

```json
{"engine":"{model}","instructions":"{system}","prompt":"{message}"}
```

If the returned object is `{"items":[{"text":"Answer"}]}`, specify `items.0.text`. The provider must return non-streaming JSON. An API that uses interactive OAuth, request signing, asynchronous jobs, a streaming-only endpoint or a proprietary binary transport needs a compatible gateway. Verify the preview and your template together. The endpoint is contacted only on an authorized request.

### Control memory

**Project memory** stores up to 80 entries with a name, category and up to 3,000 characters of text. Choose **Add memory** or review a reply with **Save to memory** before saving. Select a memory to use it. Edit, remove or clear the entries at any time. Editing removes that memory from the active selection. Save a new project copy to persist changes. Opening a project restores entries with all boxes unchecked. Store only context that research partners have agreed to share.

**Recent conversation** retains at most five exchanges within the study tab. Each exchange contains the earlier instruction and reply. The last one, three or five can be included. Earlier source labels belong to their original requests. Reattach current evidence for verification. **Clear conversation** forgets these turns and the displayed reply. It leaves saved memories, approved findings and previous downloads intact.

A follow-up retains the source and memory versions used in prior turns. Editing or withdrawing a dependency removes affected exchanges from the available conversation. An outdated or incomplete answer cannot be added to the notebook or saved as a new memory. When the provider reports truncation, the assistant excludes the partial reply from later turns. If a request fails, the response panel identifies the previous successful reply.

The preview includes all selected context. Prompt and run-record downloads can therefore contain memory content. Review these files before release. Adding a response as a draft finding is a separate decision. Reports use the findings selected for release.

### Reusing an answer as memory

When an answer depends on evidence, another memory or a prior turn, the workspace follows those links during the session. Withdrawing a source or changing an extraction deselects dependent entries and removes affected turns from the next request. Restoring the previous wording or inclusion decision does not restore an earlier approval. The stored memory text remains available for review.

A project file records which saved answers require review without duplicating the underlying evidence packet. After reopening, use **Edit** to check the text against the current evidence, revise it as needed and explicitly approve it as an independent memory before selecting it. A partial or interrupted response cannot enter recent conversation or become a draft finding. Review the destination and authorize a new request to retry.

## Review before sending

Select a task or write your own. A standalone request needs no attached source. Alternatively select individual records, reviewed notes or statistical results. Check the exact message, the system instructions and destination. A checked box is required for every request. Editing a selection, request, credential or model clears the approval. The assistant makes no model request simply because the page was opened.

- Literature packets contain selected citation fields and extracted evidence. Full documents, private excerpts and raw statistical tables are not attached automatically. Free text may still contain identifying or copyrighted material. Use only authorized material and remove personal details, local identifiers, quotations and rare combinations.
- Statistics packets include the methods, summary and at most 40 result rows. Do not treat an excerpt as a complete distribution. Record identifiers such as [R1] are scoped to the specific request. Compare each statement with the original record. The response check recognizes bracketed identifiers. It cannot establish support for a claim.
- The current key input is cleared on submission. A key is used in the configured authentication header, outside the prompt. Never type a key in a note, prompt, query or project field. Remote requests can incur charges and are subject to the provider's policies. Verify that a local service uses installed local weights if offline use is required.
- The current response is temporary. Export a run record to preserve the provider, returned model identifier, system instructions, user message, time, available token count and answer. Inspect this unencrypted file before sharing. Add a draft to Findings and verify it against the original sources before reporting. A returned alias alone does not identify an immutable model version.
- When a server is unavailable, save the prompt for later use. The other workspaces continue operating locally.

## Storage boundaries

The Windows or Linux application starts a local, single-user service and opens the browser. It accepts application requests on the loopback interface with a session token and origin check. Closing an individual tab does not save data. The process exits after approximately 30 minutes without a heartbeat or on explicit shutdown. Browser downloads follow the user's download settings. The host does not maintain a server-side project database.

**Save project** includes research notes, selected analyses and their settings, bibliographic records, retained full-text segments, coding material protocol versions and saved project memories. Statistical source files remain in the active session. The response audit does not retain its raw table on navigation. Project downloads default to passphrase protection using Web Crypto, a random 16-byte salt, PBKDF2-HMAC-SHA-256 with 600,000 iterations and AES-256-GCM with a random 12-byte nonce. Store the passphrase separately. Keep versioned backups. A plaintext project is available only by deselecting the protection option.

Downloads other than protected projects are unencrypted. Browser history, clipboard contents, device backups, input methods, extensions and third-party providers are outside the app's control. Use trusted computers, approved storage and the minimum information needed for the analysis. Restrict access to saved copies, especially where disclosure of an identity or study site could expose someone to harm.

## Reporting boundaries

The research record includes selected sections. The community summary uses the project title and reviewed entries with all five fields (the question answered, eligible population, basis, interpretation and private response route). The broader study question stays in the research record. The optional response section contains no automatic submission feature. Priorities and the return plan are opt-in sections. It does not insert quotations or detailed tables by default. A reviewed note linked to an excluded or removed source is withheld. Editing extraction fields reopens review of linked findings. Review all generated content with authorized collaborators before release.

