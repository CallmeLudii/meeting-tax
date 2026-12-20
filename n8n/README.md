# Run MeetingTax in n8n

[Download the importable workflow](https://raw.githubusercontent.com/CallmeLudii/meeting-tax/main/n8n/meeting-tax.json) · [Python alternative](../docs/CLI.md) · [Browser calculator](https://callmeludii.github.io/meeting-tax/web/)

The workflow accepts a transcript at a webhook and returns the receipt as JSON. It uses a self-hosted Ollama service for transcript analysis and integer-cent arithmetic for costs. Run the example against an instance you control.

```mermaid
flowchart LR
    A["Webhook: transcript and metadata"] --> B["Validate request"]
    B -->|invalid| E["400"]
    B -->|valid| C["Calculate costs and build prompt"]
    C --> O["Call Ollama"]
    O --> V["Validate analysis"]
    V -->|valid| H["Build JSON receipt: 200"]
    V -->|invalid| F["502"]
```

## Import and run a test

1. In the n8n workflow editor create a workflow and choose **Import from File**, then select [`meeting-tax.json`](meeting-tax.json).
2. Ensure `qwen2.5:7b-instruct` is available on the Ollama service. Node **6** configures the model. In node **7**, check that `http://127.0.0.1:11434/api/chat` reaches Ollama from the n8n process. If n8n is in a container, set the address to the Ollama host reachable from that container.
3. Use the Webhook node's **Test URL** and start listening for a test event. Send the supplied synthetic weekly sync transcript using the sample below. n8n distinguishes between the test and production URLs. [n8n Webhook documentation](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/)

```powershell
$testUrl = 'http://localhost:5678/webhook-test/meetingtax'
$body = @{
    title = 'Weekly sync (status round)'
    transcript = Get-Content -Raw -Encoding UTF8 'demo/01_status-roundup.txt'
    attendees = 'developer:3,manager:2,designer:1,other:1'
    minutes = 60
} | ConvertTo-Json
Invoke-RestMethod -Uri $testUrl -Method Post -ContentType 'application/json' -Body $body
```

Replace `$testUrl` with the exact URL shown in your editor. The cost is **545.00 EUR** with the default rates. Ollama generates the decisions, tasks and score for each run, so those fields can differ from the browser demo. The [sample JSON receipt](../docs/examples/weekly-sync.json) shows the related Python output from mock data.

## Request and workflow behavior

| Field | Meaning |
|---|---|
| `transcript` | Meeting transcript text. For an initial test, use a synthetic example. |
| `attendees` | Role counts like `developer:3,manager:2`. |
| `minutes` | Whole minutes from 1 to 600. |
| `title` | Optional label for the receipt. |

The Webhook input node is supplied as a development example without authentication. If other systems will call it, configure the exposure and authentication in your own n8n instance, and account for execution data and logs because the request contains transcript text. [n8n webhook credentials](https://docs.n8n.io/integrations/builtin/credentials/webhook/)

The role rates live in the Code node. The workflow responds with JSON and validates the model response without a retry. The CLI loads rates from a JSON file, also writes HTML and tries once more after a malformed analysis. For source changes edit [`build_workflow.py`](build_workflow.py) and run `python -I n8n/build_workflow.py` from the repository root.

## Verification

The Code nodes have automated cross-checks against Python and are exercised separately via Node.js. The project records a successful manual import check and an earlier local Ollama run through the analysis nodes. A complete Webhook-to-response run inside n8n was outside that verification. The browser demo calls neither the workflow nor Ollama.
