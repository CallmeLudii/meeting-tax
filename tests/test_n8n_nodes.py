"""The n8n Code nodes must give the same cents as the Python cost code.

Needs Node.js (any recent version). Skipped if `node` is not on PATH.
Only the Code nodes are tested here, not n8n itself.
"""

import json
import shutil
import subprocess
import unittest
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / "n8n" / "meeting-tax.json"
RUNNER = ROOT / "n8n" / "run_node.js"
NODE = shutil.which("node")


def run_node(name, payload):
    p = subprocess.run(
        [NODE, str(RUNNER), str(WORKFLOW), name],
        input=json.dumps(payload), capture_output=True, text=True, encoding="utf-8", timeout=60,
    )
    if p.returncode != 0:
        raise AssertionError(p.stderr)
    return json.loads(p.stdout)[0]


@unittest.skipUnless(NODE, "node not installed")
class N8nNodes(unittest.TestCase):
    def test_cost_matches_python_decimal(self):
        for rate in (6000, 7000, 7500, 9500):
            for people in (1, 3, 8):
                for minutes in (1, 7, 25, 45, 60, 90, 179):
                    out = run_node("5 Code Kosten rechnen", {"input": {
                        "attendees": {"x": people}, "rates": {"x": rate}, "minutes": minutes}})
                    ref = (Decimal(rate) / 100 * people * Decimal(minutes) / 60).quantize(
                        Decimal("0.01"), rounding=ROUND_HALF_UP)
                    self.assertEqual(out["cost"]["total"], str(ref), (rate, people, minutes))

    def test_bad_input_is_rejected_with_a_message(self):
        good = {"transcript": "A: hi", "attendees": "developer:2", "minutes": 30}
        for change in ({"transcript": "  "}, {"minutes": 0}, {"minutes": 12.5},
                       {"attendees": "cto:1"}, {"attendees": "developer:0"}, {"attendees": ""}):
            out = run_node("2 Code Eingabe prüfen", {"input": {"body": {**good, **change}}})
            self.assertFalse(out["ok"], change)
            self.assertTrue(out["error"])

    def test_model_answer_is_validated(self):
        bad = {"message": {"content": '{"decisions":[],"action_items":[],"score":11,"score_reason":"x","better_format":"email"}'}}
        self.assertFalse(run_node("8 Code Antwort prüfen", {"input": bad})["ok"])
        self.assertFalse(run_node("8 Code Antwort prüfen", {"input": {"error": {"message": "ECONNREFUSED"}}})["ok"])
        good = {"message": {"content": '{"decisions":[],"action_items":[],"score":2,"score_reason":"Status.","better_format":"email"}'}}
        self.assertTrue(run_node("8 Code Antwort prüfen", {"input": good})["ok"])


if __name__ == "__main__":
    unittest.main()
