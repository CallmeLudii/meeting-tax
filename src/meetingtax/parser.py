"""Read transcripts (.txt, .vtt, .srt) into a simple structure."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

_TS = re.compile(
    r"(?P<s>\d{1,2}:\d{2}:\d{2}[.,]\d{1,3}|\d{1,2}:\d{2}[.,]\d{1,3})\s*-->\s*"
    r"(?P<e>\d{1,2}:\d{2}:\d{2}[.,]\d{1,3}|\d{1,2}:\d{2}[.,]\d{1,3})"
)
_VOICE = re.compile(r"^<v\s+([^>]+)>(.*)$")
_SPEAKER = re.compile(r"^([A-Za-z][\w .'\-]{0,40}):\s+(.+)$")


@dataclass
class Segment:
    speaker: str | None
    text: str
    start: float | None = None
    end: float | None = None


@dataclass
class Transcript:
    segments: list[Segment] = field(default_factory=list)

    @property
    def speakers(self) -> list[str]:
        seen: list[str] = []
        for s in self.segments:
            if s.speaker and s.speaker not in seen:
                seen.append(s.speaker)
        return seen

    @property
    def duration_minutes(self) -> float | None:
        """Length from the timestamps, or None if the file has none."""
        ends = [s.end for s in self.segments if s.end is not None]
        return round(max(ends) / 60.0, 2) if ends else None

    def as_text(self) -> str:
        lines = []
        for s in self.segments:
            lines.append(f"{s.speaker}: {s.text}" if s.speaker else s.text)
        return "\n".join(lines)


def _seconds(ts: str) -> float:
    ts = ts.replace(",", ".")
    parts = ts.split(":")
    parts = [float(p) for p in parts]
    while len(parts) < 3:
        parts.insert(0, 0.0)
    h, m, s = parts
    return h * 3600 + m * 60 + s


def _split_speaker(line: str) -> tuple[str | None, str]:
    m = _VOICE.match(line)
    if m:
        return m.group(1).strip(), re.sub(r"</v>", "", m.group(2)).strip()
    m = _SPEAKER.match(line)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return None, line.strip()


def parse_text(raw: str, suffix: str = ".txt") -> Transcript:
    suffix = suffix.lower()
    if not raw.strip():
        raise ValueError("The transcript is empty.")
    if suffix in (".vtt", ".srt") or _TS.search(raw):
        return _parse_timed(raw)
    segs = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        sp, tx = _split_speaker(line)
        segs.append(Segment(sp, tx))
    return Transcript(segs)


def _parse_timed(raw: str) -> Transcript:
    segs: list[Segment] = []
    start = end = None
    buf: list[str] = []

    def flush():
        nonlocal buf, start, end
        if buf and start is not None:
            text = " ".join(buf).strip()
            if text:
                sp, tx = _split_speaker(text)
                segs.append(Segment(sp, tx, start, end))
        buf, start, end = [], None, None

    for line in raw.splitlines():
        line = line.strip()
        m = _TS.search(line)
        if m:
            flush()
            start, end = _seconds(m.group("s")), _seconds(m.group("e"))
            continue
        if not line:
            flush()
            continue
        if line.upper().startswith(("WEBVTT", "NOTE", "STYLE")) or line.isdigit():
            continue
        buf.append(line)
    flush()
    if not segs:
        raise ValueError("No spoken lines found in the timed transcript.")
    return Transcript(segs)


def parse_file(path: str | Path) -> Transcript:
    p = Path(path)
    return parse_text(p.read_text(encoding="utf-8-sig"), p.suffix)
