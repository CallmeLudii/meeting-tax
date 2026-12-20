# Run MeetingTax on a transcript

Start with the [offline quick start](../README.md#quick-start) to confirm your Python setup. It takes the supplied transcript and a hand-written answer through the same parser, cost engine and receipt renderer used by the local-model path.

## Inputs and outputs

| Input | What MeetingTax expects |
|---|---|
| Transcript | `.txt`, `.vtt` or `.srt`. The transcript passed to analysis is limited to 60,000 characters. |
| Participants | Counts by role, such as `developer:3,manager:2`. Names in the transcript don't determine headcount or hourly rates. |
| Duration | Minutes via `--minutes` or a metadata file. Without either, the parser can derive a duration from timecodes in VTT or SRT. |
| Rates | A JSON file mapping role names to hourly rates and specifying a currency. The included rates are examples. |
| Output | `receipt.html` to open, print or share, and `receipt.json` for another tool. |

For input shaped like `--meta meeting.json`, copy the structure of [the weekly-sync metadata](../demo/01_status-roundup.json). Keep a custom rate file alongside the repository or pass an absolute path via `--rates`.

## Use a local model

1. Start Ollama on your machine, then run `ollama pull qwen2.5:7b-instruct`.
2. Run MeetingTax with a sample transcript. This time Ollama generates the analysis.

**Windows PowerShell**

```powershell
$env:PYTHONPATH = "src"
python -m meetingtax demo/01_status-roundup.txt --meta demo/01_status-roundup.json --provider ollama --model qwen2.5:7b-instruct --out out/local-weekly-sync
```

**macOS or Linux**

```bash
PYTHONPATH=src python3 -m meetingtax demo/01_status-roundup.txt --meta demo/01_status-roundup.json --provider ollama --model qwen2.5:7b-instruct --out out/local-weekly-sync
```

3. Open the HTML and compare decisions, tasks and dates with the transcript before sharing the receipt. The request uses Ollama's `/api/chat` endpoint. [Ollama chat API documentation](https://docs.ollama.com/api/chat)

Once the sample works, replace the transcript and pass its actual duration, roles and rates. To see the available flags, run `python -m meetingtax --help` with `PYTHONPATH` set to `src`.

## How to read the result

- **Costs.** Every role gets its own line. Costs are based on the time and rates that you supplied. The HTML and JSON use the same total.
- **Decisions and action items.** The model reports what it finds in the transcript. A missing owner or due date is displayed as unspecified. The schema check validates the shape of the response, and the CLI retries once after an invalid answer.
- **Score.** Scores 1–3 map to **Could have been an email**, 4–7 to **Mixed**, and 8–10 to **Worth the time**. Use the explanation to review the format of the meeting. The score does not enter the calculation.
- **Derived metrics.** Decisions per hour normalizes the extracted count by duration. Cost per action item divides the full meeting cost by the extracted action count and is omitted when that count is zero.

## Troubleshooting

| Symptom | Check |
|---|---|
| `No module named meetingtax` | Run from the repository root and set `PYTHONPATH` to `src`. |
| Unknown role | Use a role in the rate file or add the role to a custom rate file. |
| No timestamps or minutes | Provide `--minutes` or add `minutes` to the metadata JSON. |
| Ollama cannot be reached | Check that the selected Ollama service is running and that the model is downloaded. |
| Invalid analysis | Try a shorter transcript and inspect that run manually. The CLI reports a failure if the model response remains invalid. |

[How the prompts were evaluated](../demo/MODELLLAEUFE.md) · [n8n setup](../n8n/README.md)
