"""Hostile or absurd input must give a clean message or a bounded result, never a stack trace."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

from meetingtax import cli
from meetingtax.analyze import AnalysisError, load_prompt
from meetingtax.receipt import MAX_COINS, _coins

ROOT = Path(__file__).resolve().parents[1]
TRANSCRIPT = ROOT / "demo" / "01_status-roundup.txt"
MOCK = ROOT / "demo" / "01_status-roundup.mock.json"


def run_cli(*args):
    err = io.StringIO()
    with tempfile.TemporaryDirectory() as d, redirect_stderr(err):
        code = cli.main([str(TRANSCRIPT), "--provider", "mock", "--mock-file", str(MOCK), "--out", d, *args])
    return code, err.getvalue()


class Hardening(unittest.TestCase):
    def test_coin_count_is_always_bounded(self):
        for total in ("0.00", "49.99", "2000.00", "2000.01", "1000000.00", "999999999999999.99"):
            n, unit = _coins(total)
            self.assertLessEqual(n, MAX_COINS, total)
            self.assertGreaterEqual(unit, 50)

    def test_known_coin_units_are_unchanged(self):
        self.assertEqual(_coins("545.00"), (10, 50))
        self.assertEqual(_coins("2000.00"), (40, 50))
        self.assertEqual(_coins("5000.00"), (20, 250))

    def test_bad_minutes_give_a_message(self):
        for bad in ("nan", "inf", "1e400", "-5", "0"):
            code, err = run_cli("--attendees", "developer:2", "--minutes=" + bad)
            self.assertEqual(code, 2, bad)
            self.assertIn("meetingtax:", err)
            self.assertNotIn("Traceback", err)

    def test_absurd_headcount_is_refused(self):
        code, err = run_cli("--attendees", "developer:999999999999", "--minutes", "60")
        self.assertEqual(code, 2)
        self.assertIn("not a meeting", err)

    def test_meta_file_must_be_an_object_with_valid_values(self):
        with tempfile.TemporaryDirectory() as d:
            for content in ('["a"]', '{"attendees":"developer:2","minutes":"abc"}'):
                p = Path(d) / "m.json"
                p.write_text(content, encoding="utf-8")
                code, err = run_cli("--meta", str(p))
                self.assertEqual(code, 2, content)
                self.assertNotIn("Traceback", err)

    def test_prompt_version_cannot_leave_the_folder(self):
        for bad in ("../README", "v2/../v1", "..\\x", ""):
            with self.assertRaises(AnalysisError):
                load_prompt(bad)
        self.assertTrue(load_prompt("v2"))


if __name__ == "__main__":
    unittest.main()
