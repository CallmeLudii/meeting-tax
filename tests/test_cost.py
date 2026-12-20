import json
import random
import tempfile
import unittest
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import _setup  # noqa: F401
from meetingtax.cost import (
    Rates,
    cost_per_action_item,
    decisions_per_hour,
    load_rates,
    meeting_cost,
    parse_attendees,
)

RATES = Rates("EUR", {"developer": Decimal("75"), "manager": Decimal("95"), "designer": Decimal("70"), "other": Decimal("60")})


def reference_total(attendees, minutes, rates):
    """Independent calculation with exact fractions, same rounding rule (per line, half up)."""
    total = Fraction(0)
    for role, n in attendees.items():
        line = Fraction(str(rates[role])) * n * Fraction(str(minutes)) / 60
        cents = line * 100
        rounded = int(cents + Fraction(1, 2)) if cents >= 0 else None
        total += Fraction(rounded, 100)
    return total


class CostTests(unittest.TestCase):
    def test_demo_meetings(self):
        cases = [
            ({"developer": 3, "manager": 2, "designer": 1, "other": 1}, 60, "545.00"),
            ({"developer": 1, "manager": 2, "designer": 1, "other": 1}, 45, "296.25"),
            ({"developer": 1, "manager": 1, "other": 2}, 25, "120.83"),
        ]
        for att, mins, want in cases:
            with self.subTest(att=att, mins=mins):
                self.assertEqual(str(meeting_cost(att, mins, RATES)["total"]), want)

    def test_matches_independent_reference(self):
        rnd = random.Random(7)
        roles = list(RATES.roles)
        for _ in range(500):
            att = {r: rnd.randint(1, 9) for r in rnd.sample(roles, rnd.randint(1, 4))}
            mins = rnd.choice([5, 15, 25, 30, 45, 60, 90, 117, 7.5])
            got = meeting_cost(att, mins, RATES)["total"]
            want = reference_total(att, mins, {k: v for k, v in RATES.roles.items()})
            self.assertEqual(Fraction(got), want, (att, mins))

    def test_lines_add_up_to_total(self):
        c = meeting_cost({"developer": 2, "manager": 1}, 37, RATES)
        self.assertEqual(sum(l["cost"] for l in c["lines"]), c["total"])

    def test_rounding_half_up(self):
        r = Rates("EUR", {"x": Decimal("0.30")})
        # 0.30 * 1 * 0.5h = 0.15 exactly -> stays 0.15; 0.30 * 1 * 1/60 h = 0.005 -> 0.01
        self.assertEqual(str(meeting_cost({"x": 1}, 1, r)["total"]), "0.01")

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            meeting_cost({"developer": 1}, 0, RATES)
        with self.assertRaises(ValueError):
            meeting_cost({"developer": 1}, -5, RATES)
        with self.assertRaises(ValueError):
            parse_attendees("wizard:2", RATES)
        with self.assertRaises(ValueError):
            parse_attendees("developer:0", RATES)
        with self.assertRaises(ValueError):
            parse_attendees("developer:two", RATES)
        with self.assertRaises(ValueError):
            parse_attendees("", RATES)

    def test_parse_attendees_merges_and_defaults(self):
        self.assertEqual(parse_attendees("Developer:2, developer:1,manager", RATES), {"developer": 3, "manager": 1})

    def test_ratios(self):
        self.assertEqual(str(decisions_per_hour(3, 25)), "7.20")
        self.assertEqual(str(decisions_per_hour(0, 60)), "0.00")
        self.assertEqual(str(cost_per_action_item(Decimal("120.83"), 4)), "30.21")
        self.assertIsNone(cost_per_action_item(Decimal("545.00"), 0))

    def test_load_rates(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "r.json"
            p.write_text(json.dumps({"currency": "EUR", "roles": {"Dev": 80}}), encoding="utf-8")
            self.assertEqual(load_rates(p).roles, {"dev": Decimal("80")})
            p.write_text(json.dumps({"roles": {"dev": -1}}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_rates(p)


if __name__ == "__main__":
    unittest.main()
