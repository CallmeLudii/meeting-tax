# MeetingTax

![MeetingTax — What did that meeting cost?](docs/assets/banner.jpg)

**What did that meeting cost, and what came out of it?** MeetingTax prices meeting time from headcount, role rates and duration. Its Python tool can also read a transcript with local Ollama and put decisions, action items and a meeting-format assessment on a printable receipt.

**[Try the live calculator](https://callmeludii.github.io/meeting-tax/web/)** · [Open a real sample receipt](https://callmeludii.github.io/meeting-tax/docs/examples/weekly-sync.html) · [Deutschsprachige Fallstudie](docs/FALLSTUDIE.md) · [Import into n8n](n8n/README.md)

![Python standard library](https://img.shields.io/badge/Python-standard_library-213dc2?logo=python&logoColor=white) ![Ollama available](https://img.shields.io/badge/Ollama-local_analysis-1b1b1b) ![n8n workflow](https://img.shields.io/badge/n8n-importable_workflow-d7263d?logo=n8n&logoColor=white)

[![Tests](https://github.com/CallmeLudii/meeting-tax/actions/workflows/tests.yml/badge.svg)](https://github.com/CallmeLudii/meeting-tax/actions/workflows/tests.yml)

## Try it in 60 seconds

1. Open the calculator. **Weekly sync** starts at **€545.00** for seven people and one hour.
2. Move the time slider to **30 min**. The cost falls to **€272.50**. Select the second figure in the Developer row to reduce that role from three people to two. The total becomes **€235.00**.
3. Open **Payment API decision** in the [examples](https://callmeludii.github.io/meeting-tax/web/#meetings) and choose **Show in the chart**. Select **Preview receipt** to see a breakdown, decisions, action items and the print option.

[![MeetingTax calculator showing meeting roles, example rates and the live total](docs/assets/web-demo.webp)](https://callmeludii.github.io/meeting-tax/web/)

[Watch the calculator respond to changes in meeting length](docs/assets/interactive-demo.webp).

## Three ways to use it

| Start here | Use it for | What you get |
|---|---|---|
| [Browser calculator](https://callmeludii.github.io/meeting-tax/web/) | Compare team size and meeting length or explore three synthetic examples | Live cost and a printable receipt. Sample analyses are written by hand. |
| [Python CLI](docs/CLI.md) | Analyze a transcript you can process locally | A standalone HTML receipt and structured JSON with costs, decisions, tasks and score. |
| [n8n workflow](n8n/README.md) | Run transcript analysis behind a webhook in an n8n instance you control | An importable workflow that returns a receipt as JSON. It uses your own Ollama instance. |

| Sample | People · Duration | Cost | Decisions · Actions | Sample score |
|---|---:|---:|---:|---|
| Weekly sync | 7 · 60 min | €545.00 | 0 · 1 | 2/10 · Could have been an email |
| Invoice export planning | 5 · 45 min | €296.25 | 2 · 3 | 5/10 · Mixed |
| Payment API decision | 4 · 25 min | €120.83 | 3 · 4 | 9/10 · Worth the time |

## Quick start

From a clone or an extracted copy of the repository, run the weekly-sync example. Python 3.12 was used for verification. The example uses a hand-written answer and needs no model download.

**Windows PowerShell**

```powershell
$env:PYTHONPATH = "src"
python -m meetingtax demo/01_status-roundup.txt --meta demo/01_status-roundup.json --provider mock --mock-file demo/01_status-roundup.mock.json --out out/weekly-sync
```

**macOS or Linux**

```bash
PYTHONPATH=src python3 -m meetingtax demo/01_status-roundup.txt --meta demo/01_status-roundup.json --provider mock --mock-file demo/01_status-roundup.mock.json --out out/weekly-sync
```

Open `out/weekly-sync/receipt.html` in a browser. `receipt.json` contains the same result in machine-readable form. Use the [CLI guide](docs/CLI.md) for your own rates, transcript formats and local Ollama.

## What goes into the receipt

```mermaid
flowchart LR
    M["Roles, headcount, duration"] --> C["Cost per role and total"]
    R["Example or configured rates"] --> C
    T["Transcript: TXT, VTT or SRT"] --> P["Python parser"]
    P --> O["Local Ollama or mock fixture"]
    O --> V["Validate score and extracted fields"]
    C --> H["HTML and JSON receipt"]
    V --> H
```

The cost for each role is hourly rate × headcount × minutes ÷ 60, rounded half up to cents. The total sums the rounded role lines. The model reads the transcript for meeting content and proposes a format. The applied rates are examples. The score is a qualitative assessment of the meeting format.

The browser calculator has no transcript field and performs its calculations in the browser. The CLI points to `127.0.0.1:11434` by default. If you set a different `--host`, the transcript goes to that server. Receipt files include extracted content and should be handled like the underlying meeting notes.

## What was measured

- **41 automated tests** cover CLI output, input parsing, validation, HTML escaping, n8n Code nodes and 500 generated arithmetic cases against a reference implementation. Run `python -m unittest discover -s tests` from the root. Node.js is needed for the n8n node tests.
- **18 recorded local model runs** compare prompts v1 and v2 on three synthetic transcripts. Against the hand-written reference, v2 matched the stamp category in 9/9 runs and the action count in 0/9. Ten additional v3 runs and four additional v2 runs extend the comparison to two more scenarios. The [evaluation notes and raw outputs](demo/MODELLLAEUFE.md) show what was measured and why v2 stayed the default.
- The workflow's Code nodes are tested outside n8n. The [workflow guide](n8n/README.md) records the import check and the scope of runtime verification.

## Orientierung auf Deutsch

MeetingTax hilft dabei, Aufwand und Ergebnis von Meetings nebeneinander zu sehen. Für Projektleitung und Management zeigt die Fallstudie, wann ein schriftliches Update eine sinnvolle Variante sein könnte und wann ein kürzerer Entscheidungs-Call wertvoll ist. [Fallstudie mit Rechenweg, Szenarien und Fragen für einen Pilotversuch](docs/FALLSTUDIE.md)

## Project files and usage

| Path | Contents |
|---|---|
| [`web/`](web/) | Static calculator, example panels, transcript/receipt comparison, print layout |
| [`src/meetingtax/`](src/meetingtax/) | CLI, transcript parser, cost engine, analysis providers and receipt generation |
| [`config/`](config/) and [`prompts/`](prompts/) | Example rates, scoring rubric and prompt experiments |
| [`demo/`](demo/) | Five synthetic transcripts, reference answers and recorded model runs |
| [`n8n/`](n8n/) and [`tests/`](tests/) | Workflow export, generator, node harness and automated checks |

Created by **Erik Rusert-Beck**. This showcase is published for evaluation. No open-source license is offered for the current version. Jost is distributed under the [SIL Open Font License](docs/OFL-Jost.txt). The existing logo and new launch images are AI-generated. [Image provenance and prompts](docs/BILDER.md)
