"""Build the receipt data and render it as JSON and as a self-contained HTML page."""

from __future__ import annotations

import base64
import html
from decimal import Decimal
from pathlib import Path

from .cost import cost_per_action_item, decisions_per_hour

FORMAT_LABEL = {
    "email": "an email",
    "chat_message": "a chat message",
    "short_doc": "a short document",
    "meeting_needed": "a meeting",
}

DISCLAIMER = (
    "Cost is an estimate from the hourly rates you entered. "
    "The score is an AI opinion about the meeting, not a judgement of people."
)


def stamp_for(score: int) -> tuple[str, str]:
    """(text, kind) where kind is 'bad', 'mid' or 'good'."""
    if score <= 3:
        return "COULD HAVE BEEN AN EMAIL", "bad"
    if score >= 8:
        return "WORTH THE TIME", "good"
    return "MIXED", "mid"


def build_receipt(
    cost: dict,
    analysis: dict,
    *,
    title: str = "Meeting",
    prompt_version: str = "",
    is_sample: bool = False,
) -> dict:
    n_dec = len(analysis["decisions"])
    n_act = len(analysis["action_items"])
    per_item = cost_per_action_item(cost["total"], n_act)
    stamp, kind = stamp_for(analysis["score"])
    return {
        "title": title,
        "currency": cost["currency"],
        "minutes": str(cost["minutes"]),
        "people": cost["people"],
        "lines": [
            {
                "role": l["role"],
                "people": l["people"],
                "rate_per_hour": str(l["rate_per_hour"]),
                "cost": str(l["cost"]),
            }
            for l in cost["lines"]
        ],
        "total": str(cost["total"]),
        "decisions": analysis["decisions"],
        "action_items": analysis["action_items"],
        "decisions_per_hour": str(decisions_per_hour(n_dec, cost["minutes"])),
        "cost_per_action_item": None if per_item is None else str(per_item),
        "score": analysis["score"],
        "score_reason": analysis["score_reason"],
        "better_format": analysis["better_format"],
        "stamp": stamp,
        "stamp_kind": kind,
        "prompt_version": prompt_version,
        "disclaimer": (
            "Cost is an estimate from the hourly rates you entered. "
            "The decisions, action items and score are sample analysis supplied with the mock input."
            if is_sample
            else DISCLAIMER
        ),
    }


def _e(x) -> str:
    return html.escape(str(x), quote=True)


def _money(cur: str, v: str) -> str:
    sym = {"EUR": "€", "USD": "$", "GBP": "£"}.get(cur, cur + " ")
    return f"{sym}{Decimal(v):,.2f}"


def _font_face() -> str:
    """Embed Jost if the repo's font file is next to the package; otherwise fall back to system fonts."""
    f = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "jost-latin.woff2"
    try:
        b64 = base64.b64encode(f.read_bytes()).decode("ascii")
    except OSError:
        return ""
    return ('@font-face{font-family:"Jost";font-weight:100 900;font-display:swap;'
            f'src:url(data:font/woff2;base64,{b64}) format("woff2")}}')


CSS = """
:root{--ground:#F5F7FB;--panel:#fff;--ink:#12161F;--soft:#434B5E;--faint:#12161F26;--blue:#2347C5;--red:#E2402B;--red-ink:#C42E1A}
*{box-sizing:border-box;margin:0}
body{background:var(--ground);color:var(--ink);font-family:"Jost","Futura","Century Gothic",system-ui,sans-serif;
font-size:17px;line-height:1.4;padding:32px 14px}
.sheet{max-width:640px;margin:0 auto;background:var(--panel);border:3px solid var(--ink);border-radius:6px;padding:28px 30px 30px;
display:flex;flex-direction:column;gap:22px}
header h1{font-size:30px;font-weight:800;letter-spacing:-.02em;line-height:1.05}
header p{color:var(--soft);font-weight:600;margin-top:4px}
.brand{font-weight:800;font-size:14px;letter-spacing:.08em;text-transform:uppercase;color:var(--soft);margin-bottom:8px}
.rows{border-top:3px solid var(--ink)}
.r{display:grid;grid-template-columns:118px 1fr 112px;align-items:center;gap:12px;min-height:56px;border-bottom:2px solid var(--faint)}
.r b{font-weight:700;text-transform:capitalize}
.r small{display:block;color:var(--soft);font-weight:500;font-size:14px}
.figs{display:flex;gap:4px;flex-wrap:wrap;color:var(--blue)}
.figs svg{width:17px;height:34px;fill:currentColor}
.amt{text-align:right;font-weight:800;font-size:21px;font-variant-numeric:tabular-nums}
.total{display:flex;justify-content:space-between;align-items:baseline}
.total span{font-weight:700;font-size:19px}
.total strong{color:var(--red);font-size:58px;font-weight:800;letter-spacing:-.02em;line-height:.95;font-variant-numeric:tabular-nums}
.coins{display:flex;gap:5px;flex-wrap:wrap}
.coins svg{width:26px;height:26px;color:var(--red)}
.legend{color:var(--soft);font-weight:600;font-size:14px;margin-top:6px}
h2{font-size:14px;font-weight:700;color:var(--soft);text-transform:uppercase;letter-spacing:.06em;margin-bottom:8px}
ul{list-style:none;padding:0;display:flex;flex-direction:column;gap:8px}
li{display:grid;grid-template-columns:22px 1fr;gap:10px}
li svg{width:20px;height:20px;margin-top:2px}
.none{color:var(--soft)}
.small{font-size:14px;color:var(--soft)}
.score{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.score strong{font-size:34px;font-weight:800;line-height:1}
.units{display:flex;gap:4px}
.units i{display:block;width:17px;height:17px;border:2px solid var(--ink);border-radius:2px}
.units i.f{background:var(--blue);border-color:var(--blue)}
.stamp{display:inline-block;transform:rotate(-4deg);border:3px solid;border-radius:5px;padding:3px 12px;font-weight:800;
font-size:17px;letter-spacing:.04em}
.stamp.bad{color:var(--red-ink)}.stamp.good{color:var(--blue)}.stamp.mid{color:var(--ink)}
.why{margin-top:10px}
footer{border-top:2px solid var(--faint);padding-top:14px}
@media (max-width:520px){.sheet{padding:20px 16px}.r{grid-template-columns:1fr auto;grid-template-areas:"a c" "b b"}
.r>:nth-child(1){grid-area:a}.r>:nth-child(2){grid-area:b}.r>:nth-child(3){grid-area:c}.total strong{font-size:44px}}
@media print{body{background:#fff;padding:0}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
"""

SYMBOLS = (
    '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
    '<symbol id="p" viewBox="0 0 40 80"><circle cx="20" cy="11" r="9"/>'
    '<path d="M6 24H34A6 6 0 0 1 40 30V52H33V80H21V56H19V80H7V52H0V30A6 6 0 0 1 6 24Z"/></symbol>'
    '<symbol id="tick" viewBox="0 0 24 24"><path d="M3 13l6 6L21 5" fill="none" stroke="currentColor" stroke-width="3.5"/></symbol>'
    '<symbol id="arrow" viewBox="0 0 24 24"><path d="M2 12h17M13 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="3.5"/></symbol>'
    '<symbol id="coin" viewBox="0 0 40 40"><circle cx="20" cy="20" r="18" fill="currentColor"/>'
    '<circle cx="20" cy="20" r="11" fill="none" stroke="#fff" stroke-width="3"/></symbol>'
    "</defs></svg>"
)

MAX_FIGS = 12
MAX_COINS = 40


def _coins(total: str) -> tuple[int, int]:
    """(coin count, euro per coin): 1 coin = 50, or 250 when that would be more than MAX_COINS."""
    t = Decimal(total)
    unit = 50
    while t > unit * MAX_COINS:
        unit *= 5
    return int(t // unit), unit


def render_html(r: dict) -> str:
    cur = r["currency"]
    rows = ""
    for l in r["lines"]:
        n = int(l["people"])
        if n <= 0:
            continue
        shown = min(n, MAX_FIGS)
        figs = "".join('<svg viewBox="0 0 40 80" aria-hidden="true"><use href="#p"/></svg>' for _ in range(shown))
        more = f' <span class="small">+{n - shown}</span>' if n > shown else ""
        rows += (
            f'<div class="r"><div><b>{_e(l["role"])}</b>'
            f'<small>{_e(_money(cur, l["rate_per_hour"]))}/h, {_e(r["minutes"])} min</small></div>'
            f'<div class="figs" role="img" aria-label="{n} people">{figs}{more}</div>'
            f'<div class="amt">{_e(_money(cur, l["cost"]))}</div></div>'
        )
    n_coins, unit = _coins(r["total"])
    coins = "".join('<svg viewBox="0 0 40 40" aria-hidden="true"><use href="#coin"/></svg>' for _ in range(n_coins))
    sym = {"EUR": "€", "USD": "$", "GBP": "£"}.get(cur, cur + " ")
    tick = '<svg style="color:var(--blue)" viewBox="0 0 24 24" aria-hidden="true"><use href="#tick"/></svg>'
    arrow = '<svg style="color:var(--ink)" viewBox="0 0 24 24" aria-hidden="true"><use href="#arrow"/></svg>'
    decisions = "".join(f"<li>{tick}<span>{_e(d['text'])}</span></li>" for d in r["decisions"]) or '<li><span></span><span class="none">None. Nothing was decided.</span></li>'
    items = "".join(
        f"<li>{arrow}<span>{_e(a['task'])}"
        + (f' <span class="small">({_e(a["owner"])}' if a["owner"] else "")
        + (f", {_e(a['due'])}" if a["owner"] and a["due"] else "")
        + (")</span>" if a["owner"] else "")
        + (f' <span class="small">(due {_e(a["due"])})</span>' if not a["owner"] and a["due"] else "")
        + "</span></li>"
        for a in r["action_items"]
    ) or '<li><span></span><span class="none">None.</span></li>'
    per_item = "n/a (no action items)" if r["cost_per_action_item"] is None else _money(cur, r["cost_per_action_item"])
    score = int(r["score"])
    units = "".join(f'<i class="f"></i>' if i < score else "<i></i>" for i in range(10))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MeetingTax receipt: {_e(r['title'])}</title>
<style>{_font_face()}{CSS}</style></head><body>
{SYMBOLS}
<main class="sheet">
<header><div class="brand">MeetingTax</div><h1>{_e(r['title'])}</h1><p>{_e(r['people'])} people, {_e(r['minutes'])} min</p></header>
<div class="rows">{rows}</div>
<div><div class="total"><span>Total</span><strong>{_e(_money(cur, r['total']))}</strong></div>
<div class="coins" role="img" aria-label="{n_coins} coins of {_e(sym)}{unit}" style="margin-top:12px">{coins}</div>
<div class="legend">1 figure = 1 person, 1 coin = {_e(sym)}{unit} (rounded down)</div></div>
<section><h2>Decisions: {len(r['decisions'])}</h2><ul>{decisions}</ul>
<p class="small" style="margin-top:8px">Decisions per hour: {_e(r['decisions_per_hour'])}</p></section>
<section><h2>Action items: {len(r['action_items'])}</h2><ul>{items}</ul>
<p class="small" style="margin-top:8px">Cost per action item: {_e(per_item)}</p></section>
<section><h2>Meeting score</h2><div class="score"><strong>{score}/10</strong><span class="units" role="img" aria-label="score {score} of 10">{units}</span>
<span class="stamp {_e(r['stamp_kind'])}">{_e(r['stamp'])}</span></div>
<p class="small" style="margin-top:6px">1 = could have been an email, 10 = really needed. Better as: {_e(FORMAT_LABEL.get(r['better_format'], r['better_format']))}.</p>
<p class="why">{_e(r['score_reason'])}</p></section>
<footer class="small">{_e(r['disclaimer'])}</footer>
</main></body></html>
"""
