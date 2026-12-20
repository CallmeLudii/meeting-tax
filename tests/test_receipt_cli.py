import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

import _setup  # noqa: F401
from meetingtax.cli import main
from meetingtax.cost import Rates, meeting_cost
from meetingtax.receipt import build_receipt, render_html, stamp_for

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "demo"
RATES = Rates("EUR", {"developer": Decimal("75"), "other": Decimal("60")})


def analysis(score=5, decisions=("A",), items=(("T", "Sam", None),), reason="ok"):
    return {
        "decisions": [{"text": d} for d in decisions],
        "action_items": [{"task": t, "owner": o, "due": d} for t, o, d in items],
        "score": score,
        "score_reason": reason,
        "better_format": "email",
    }


class ReceiptTests(unittest.TestCase):
    def test_stamp_thresholds(self):
        self.assertEqual(stamp_for(1)[1], "bad")
        self.assertEqual(stamp_for(3)[1], "bad")
        self.assertEqual(stamp_for(4)[1], "mid")
        self.assertEqual(stamp_for(7)[1], "mid")
        self.assertEqual(stamp_for(8)[1], "good")
        self.assertEqual(stamp_for(10)[1], "good")

    def test_receipt_numbers(self):
        c = meeting_cost({"developer": 2, "other": 1}, 30, RATES)
        r = build_receipt(c, analysis(items=(("a", None, None), ("b", None, None))))
        self.assertEqual(r["total"], "105.00")
        self.assertEqual(r["decisions_per_hour"], "2.00")
        self.assertEqual(r["cost_per_action_item"], "52.50")
        self.assertEqual(sum(Decimal(l["cost"]) for l in r["lines"]), Decimal(r["total"]))
        json.dumps(r)  # must be JSON-serialisable

    def test_no_action_items(self):
        c = meeting_cost({"developer": 1}, 60, RATES)
        r = build_receipt(c, analysis(items=()))
        self.assertIsNone(r["cost_per_action_item"])
        self.assertIn("n/a", render_html(r))

    def test_html_is_escaped(self):
        c = meeting_cost({"developer": 1}, 60, RATES)
        evil = '<script>alert(1)</script>"><img src=x onerror=alert(2)>'
        r = build_receipt(c, analysis(decisions=(evil,), items=((evil, evil, evil),), reason=evil), title=evil)
        page = render_html(r)
        self.assertNotIn("<script>", page)
        self.assertNotIn("<img src=x", page)
        self.assertIn("&lt;script&gt;", page)


class CliTests(unittest.TestCase):
    def run_demo(self, name):
        with tempfile.TemporaryDirectory() as d:
            code = main(
                [
                    str(DEMO / f"{name}.txt"),
                    "--meta", str(DEMO / f"{name}.json"),
                    "--provider", "mock",
                    "--mock-file", str(DEMO / f"{name}.mock.json"),
                    "--out", d,
                ]
            )
            self.assertEqual(code, 0)
            data = json.loads((Path(d) / "receipt.json").read_text(encoding="utf-8"))
            page = (Path(d) / "receipt.html").read_text(encoding="utf-8")
            return data, page

    def test_three_demos(self):
        want = {
            "01_status-roundup": ("545.00", 2, "bad"),
            "02_feature-planning": ("296.25", 5, "mid"),
            "03_incident-decision": ("120.83", 9, "good"),
        }
        for name, (total, score, kind) in want.items():
            with self.subTest(name=name):
                data, page = self.run_demo(name)
                self.assertEqual(data["total"], total)
                self.assertEqual(data["score"], score)
                self.assertEqual(data["stamp_kind"], kind)
                self.assertIn("sample analysis", data["disclaimer"])
                self.assertIn("MeetingTax receipt", page)
                self.assertIn(f"€{Decimal(total):,.2f}", page)

    def test_errors_return_2(self):
        self.assertEqual(main([str(DEMO / "01_status-roundup.txt")]), 2)  # no attendees
        self.assertEqual(main([str(DEMO / "nope.txt"), "--attendees", "developer:1", "--minutes", "5"]), 2)
        self.assertEqual(
            main([str(DEMO / "01_status-roundup.txt"), "--attendees", "wizard:1", "--minutes", "5"]), 2
        )
        self.assertEqual(
            main([str(DEMO / "01_status-roundup.txt"), "--attendees", "developer:1", "--minutes", "5",
                  "--provider", "mock"]), 2
        )

    def test_minutes_required_without_timestamps(self):
        self.assertEqual(main([str(DEMO / "01_status-roundup.txt"), "--attendees", "developer:1",
                               "--provider", "mock", "--mock-file", str(DEMO / "01_status-roundup.mock.json")]), 2)


if __name__ == "__main__":
    unittest.main()
