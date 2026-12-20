"""Command line: python -m meetingtax <transcript> --attendees developer:3,manager:1 --minutes 60"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .analyze import AnalysisError, analyze
from .cost import load_rates, meeting_cost, parse_attendees
from .llm import MockProvider, OllamaProvider, ProviderError
from .parser import parse_file
from .receipt import build_receipt, render_html

ROOT = Path(__file__).resolve().parents[2]


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="meetingtax", description="Put a price tag on a meeting.")
    p.add_argument("transcript", help="path to a .txt, .vtt or .srt transcript")
    p.add_argument("--meta", help="JSON file with 'attendees', 'minutes' and optional 'title'")
    p.add_argument("--attendees", help="for example developer:3,manager:2")
    p.add_argument("--minutes", type=float, help="real length of the meeting in minutes")
    p.add_argument("--title", default=None)
    p.add_argument("--rates", default=str(ROOT / "config" / "rates.json"))
    p.add_argument("--provider", choices=["ollama", "mock"], default="ollama")
    p.add_argument("--model", default="qwen2.5:7b-instruct", help="Ollama model name")
    p.add_argument("--host", default="http://127.0.0.1:11434")
    p.add_argument("--mock-file", help="JSON answer to return when --provider mock")
    p.add_argument("--prompt", default="v2", help="prompt version in prompts/")
    p.add_argument("--out", default="out", help="folder for receipt.html and receipt.json")
    return p


def main(argv: list[str] | None = None) -> int:
    a = build_parser().parse_args(argv)
    try:
        meta = json.loads(Path(a.meta).read_text(encoding="utf-8")) if a.meta else {}
        if not isinstance(meta, dict):
            raise ValueError("the --meta file must contain a JSON object")
        attendees_spec = a.attendees or meta.get("attendees")
        if not attendees_spec:
            raise ValueError("give --attendees (or 'attendees' in the --meta file)")
        tr = parse_file(a.transcript)
        minutes = a.minutes or meta.get("minutes") or tr.duration_minutes
        if not minutes:
            raise ValueError("the transcript has no timestamps: give --minutes")
        rates = load_rates(a.rates)
        attendees = parse_attendees(attendees_spec, rates)
        cost = meeting_cost(attendees, minutes, rates)

        if a.provider == "mock":
            if not a.mock_file:
                raise ValueError("--provider mock needs --mock-file")
            provider = MockProvider(Path(a.mock_file).read_text(encoding="utf-8"))
        else:
            provider = OllamaProvider(a.model, a.host)

        analysis = analyze(
            tr.as_text(), provider, people=cost["people"], minutes=float(minutes), prompt_version=a.prompt
        )
        receipt = build_receipt(
            cost,
            analysis,
            title=a.title or meta.get("title") or Path(a.transcript).stem,
            prompt_version=a.prompt,
            is_sample=provider.name == "mock",
        )
    except (ValueError, AnalysisError, ProviderError, OSError, ArithmeticError, TypeError) as e:
        print(f"meetingtax: {e}", file=sys.stderr)
        return 2

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False), encoding="utf-8")
    (out / "receipt.html").write_text(render_html(receipt), encoding="utf-8")
    print(f"{receipt['title']}: total {receipt['currency']} {receipt['total']}, score {receipt['score']}/10 -> {out}")
    return 0
