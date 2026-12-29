#!/usr/bin/env python3
"""Tests for storyboard_check.py. Run: python3 -m unittest test_storyboard_check
(from this folder) or python3 test_storyboard_check.py"""
import argparse
import unittest

import storyboard_check as sc

OPTS = argparse.Namespace(
    min_beats=4, max_beats=12, min_duration=15.0, max_duration=90.0,
    tolerance=5.0, min_wps=1.6, max_wps=3.2,
    min_beat_wps=1.0, max_beat_wps=3.6,
)


def beat(role, start, duration, narration, visual="something on screen", audio="room tone"):
    return {"role": role, "start_s": start, "duration_s": duration,
            "narration": narration, "visual": visual, "audio": audio}


VALID = {"title": "t", "target_duration_s": 20, "beats": [
    beat("hook", 0, 4, "Why does this simple lever lift a car?"),
    beat("misconception", 4, 5, "Most people think the answer is brute strength alone."),
    beat("mechanism", 9, 6, "A long arm trades distance for force at the pivot point."),
    beat("payoff-loop", 15, 5, "Push far, lift heavy. That trade is the whole trick."),
]}


class TestCheck(unittest.TestCase):
    def test_valid_spec_passes(self):
        errors, _, stats = sc.check(VALID, OPTS)
        self.assertEqual(errors, [])
        self.assertEqual(stats["beats"], 4)
        self.assertEqual(stats["duration_s"], 20)

    def test_missing_hook_fails(self):
        spec = {"beats": [dict(b) for b in VALID["beats"]]}
        spec["beats"][0] = beat("mechanism", 0, 4, "Levers multiply force through geometry.")
        errors, _, _ = sc.check(spec, OPTS)
        self.assertTrue(any("hook" in e for e in errors), errors)

    def test_too_fast_narration_fails(self):
        spec = {"beats": [dict(b) for b in VALID["beats"]]}
        spec["beats"][1] = beat("misconception", 4, 2,
                                " ".join(["word"] * 20) + ".")
        spec["beats"][2]["start_s"] = 6
        spec["beats"][3]["start_s"] = 12
        errors, _, _ = sc.check(spec, OPTS)
        self.assertTrue(any("words/s" in e for e in errors), errors)

    def test_gap_in_start_times_fails(self):
        spec = {"beats": [dict(b) for b in VALID["beats"]]}
        spec["beats"][2]["start_s"] = 11  # previous beats end at 9
        errors, _, _ = sc.check(spec, OPTS)
        self.assertTrue(any("cumulative" in e for e in errors), errors)

    def test_empty_beats_fails(self):
        errors, _, _ = sc.check({"beats": []}, OPTS)
        self.assertTrue(errors)

    def test_is_hook_variants(self):
        self.assertTrue(sc.is_hook({"role": "hook", "narration": "A statement."}))
        self.assertTrue(sc.is_hook({"narration": "Coins get rejected. Why?"}))
        self.assertTrue(sc.is_hook({"narration": "Imagine a bridge made of paper."}))
        self.assertFalse(sc.is_hook({"narration": "Bridges carry loads to abutments."}))


class TestMarkdownParsing(unittest.TestCase):
    MD = """# Demo

| Beat | Role | Start | Duration | Narration | Visual | Audio |
|---|---|---|---|---|---|---|
| 1 | hook | 0s | 4s | Why does this lever lift a car? | Lever under car | room tone |
| 2 | misconception | 4s | 5s | Most people think it is brute strength alone. | Straining person | creak |
| 3 | mechanism | 9s | 6s | A long arm trades distance for force at the pivot. | Diagram | click |
| 4 | payoff-loop | 15s | 5s | Push far, lift heavy. That is the whole trick. | Opening shot | thunk |
"""

    def test_table_parses_and_passes(self):
        spec = sc.parse_markdown_table(self.MD)
        self.assertEqual(len(spec["beats"]), 4)
        errors, _, _ = sc.check(spec, OPTS)
        self.assertEqual(errors, [])

    def test_no_table_raises(self):
        with self.assertRaises(ValueError):
            sc.parse_markdown_table("# Just prose, no table.\n")


if __name__ == "__main__":
    unittest.main(verbosity=2)
