"""Cost math. Done in code on purpose: exact, testable, no AI involved.

Rule: every role line is rate x people x hours, rounded to whole cents
(half up). The total is the sum of the rounded lines, so the receipt adds up.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

CENT = Decimal("0.01")
MAX_PEOPLE_PER_ROLE = 10_000


@dataclass
class Rates:
    currency: str
    roles: dict[str, Decimal]
    note: str = ""


def load_rates(path: str | Path) -> Rates:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    roles = {str(k).lower(): Decimal(str(v)) for k, v in data["roles"].items()}
    if not roles:
        raise ValueError("rates file has no roles")
    if any(v < 0 for v in roles.values()):
        raise ValueError("hourly rates must not be negative")
    return Rates(data.get("currency", "EUR"), roles, data.get("note", ""))


def parse_attendees(spec: str, rates: Rates) -> dict[str, int]:
    """'developer:3,manager:2' -> {'developer': 3, 'manager': 2}"""
    out: dict[str, int] = {}
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        role, _, n = part.partition(":")
        role = role.strip().lower()
        try:
            count = int(n) if n.strip() else 1
        except ValueError:
            raise ValueError(f"'{part}': the number of people must be a whole number")
        if count < 1:
            raise ValueError(f"'{part}': need at least 1 person")
        if count > MAX_PEOPLE_PER_ROLE:
            raise ValueError(f"'{part}': more than {MAX_PEOPLE_PER_ROLE} people in one role is not a meeting")
        if role not in rates.roles:
            known = ", ".join(sorted(rates.roles))
            raise ValueError(f"unknown role '{role}'. Known roles: {known}")
        out[role] = out.get(role, 0) + count
    if not out:
        raise ValueError("no attendees given")
    return out


def _money(x: Decimal) -> Decimal:
    return x.quantize(CENT, rounding=ROUND_HALF_UP)


def meeting_cost(attendees: dict[str, int], minutes: float | int | str, rates: Rates) -> dict:
    try:
        mins = Decimal(str(minutes))
    except ArithmeticError:
        raise ValueError(f"'{minutes}' is not a valid number of minutes") from None
    if not mins.is_finite():
        raise ValueError(f"'{minutes}' is not a valid number of minutes")
    if mins <= 0:
        raise ValueError("the duration must be greater than 0 minutes")
    hours = mins / Decimal(60)
    lines = []
    total = Decimal("0")
    for role, count in attendees.items():
        rate = rates.roles[role]
        line = _money(rate * count * hours)
        total += line
        lines.append({"role": role, "people": count, "rate_per_hour": rate, "cost": line})
    return {
        "currency": rates.currency,
        "minutes": mins,
        "people": sum(attendees.values()),
        "lines": lines,
        "total": total,
    }


def decisions_per_hour(decisions: int, minutes: float | int | str) -> Decimal:
    hours = Decimal(str(minutes)) / Decimal(60)
    return (Decimal(decisions) / hours).quantize(CENT, rounding=ROUND_HALF_UP)


def cost_per_action_item(total: Decimal, action_items: int) -> Decimal | None:
    """None if the meeting produced no action items (nothing to divide by)."""
    if action_items <= 0:
        return None
    return _money(total / Decimal(action_items))
