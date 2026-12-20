import unittest

import _setup  # noqa: F401
from meetingtax.parser import parse_text

VTT = """WEBVTT

1
00:00:01.000 --> 00:00:05.000
<v Alex>Welcome everyone.</v>

2
00:00:05.500 --> 00:30:00.000
<v Kim>We decide on CSV.</v>
"""

SRT = """1
00:00:01,000 --> 00:00:04,000
Alex: Hello there

2
00:59:00,000 --> 01:00:00,000
Kim: Bye
"""


class ParserTests(unittest.TestCase):
    def test_plain_text_with_speakers(self):
        t = parse_text("Alex: Hi\nKim: Hello there: friend\n\nno speaker line")
        self.assertEqual(t.speakers, ["Alex", "Kim"])
        self.assertEqual(t.segments[1].text, "Hello there: friend")
        self.assertIsNone(t.segments[2].speaker)
        self.assertIsNone(t.duration_minutes)

    def test_vtt(self):
        t = parse_text(VTT, ".vtt")
        self.assertEqual(t.speakers, ["Alex", "Kim"])
        self.assertEqual(t.duration_minutes, 30.0)

    def test_srt(self):
        t = parse_text(SRT, ".srt")
        self.assertEqual(t.speakers, ["Alex", "Kim"])
        self.assertEqual(t.duration_minutes, 60.0)

    def test_timestamps_found_even_with_txt_suffix(self):
        self.assertEqual(parse_text(SRT, ".txt").duration_minutes, 60.0)

    def test_empty_and_garbage(self):
        with self.assertRaises(ValueError):
            parse_text("   \n ")
        with self.assertRaises(ValueError):
            parse_text("WEBVTT\n\n", ".vtt")

    def test_as_text_roundtrip(self):
        t = parse_text("Alex: Hi\nKim: Yo")
        self.assertEqual(t.as_text(), "Alex: Hi\nKim: Yo")


if __name__ == "__main__":
    unittest.main()
