#!/usr/bin/env python3
"""Tests for council_record.py. Standard library only.

Run from the skill root:
    python3 -m unittest discover -s tools -p 'test_*.py'
or directly:
    python3 tools/test_council_record.py
"""

import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
SKILL_DIR = TOOLS_DIR.parent
EXAMPLE = SKILL_DIR / "examples" / "operation-100-stars-naming.json"

spec = importlib.util.spec_from_file_location(
    "council_record", TOOLS_DIR / "council_record.py")
council_record = importlib.util.module_from_spec(spec)
spec.loader.exec_module(council_record)


def load_example():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def minimal_record():
    return {
        "schema_version": "1.0",
        "id": "test-debate",
        "title": "Test debate",
        "date": "2026-12-30",
        "template": "final-decision",
        "question": "Ship it?",
        "constraints": ["Budget is $0"],
        "status": "completed",
        "participants": [
            {"id": "a", "name": "A", "role": "chair", "status": "present"},
            {"id": "b", "name": "B", "role": "dissenter", "status": "present"},
        ],
        "evidence": [
            {"id": "ev1", "title": "Test run", "kind": "test",
             "summary": "It passed.", "verified": True},
        ],
        "claims": [
            {"id": "c1", "author": "a", "text": "Ship it.",
             "stance": "proposal", "confidence": 0.8,
             "evidence_ids": ["ev1"]},
        ],
        "objections": [
            {"id": "o1", "author": "b", "target_claim_id": "c1",
             "text": "Too early.", "severity": "medium", "status": "open"},
        ],
        "unresolved_disagreements": [],
        "decision": {
            "status": "decided",
            "summary": "Ship it.",
            "rationale": "Evidence supports it.",
            "based_on_claim_ids": ["c1"],
            "actions": [{"owner": "A", "action": "Ship", "due": "Friday"}],
        },
    }


class ValidateTests(unittest.TestCase):
    def test_minimal_record_is_valid(self):
        self.assertEqual(council_record.validate_record(minimal_record()), [])

    def test_real_example_is_valid(self):
        self.assertEqual(council_record.validate_record(load_example()), [])

    def test_missing_top_level_field(self):
        record = minimal_record()
        del record["question"]
        errors = council_record.validate_record(record)
        self.assertTrue(any("question" in e for e in errors), errors)

    def test_unknown_field_rejected(self):
        record = minimal_record()
        record["surprise"] = True
        errors = council_record.validate_record(record)
        self.assertTrue(any("surprise" in e for e in errors), errors)

    def test_bad_schema_version(self):
        record = minimal_record()
        record["schema_version"] = "2.0"
        errors = council_record.validate_record(record)
        self.assertTrue(any("schema_version" in e for e in errors), errors)

    def test_bad_date(self):
        record = minimal_record()
        record["date"] = "2026-02-30"
        errors = council_record.validate_record(record)
        self.assertTrue(any("date" in e for e in errors), errors)

    def test_confidence_out_of_range(self):
        record = minimal_record()
        record["claims"][0]["confidence"] = 1.5
        errors = council_record.validate_record(record)
        self.assertTrue(any("confidence" in e for e in errors), errors)

    def test_confidence_bool_is_not_a_number(self):
        record = minimal_record()
        record["claims"][0]["confidence"] = True
        errors = council_record.validate_record(record)
        self.assertTrue(any("confidence" in e for e in errors), errors)

    def test_duplicate_claim_ids(self):
        record = minimal_record()
        record["claims"].append(copy.deepcopy(record["claims"][0]))
        errors = council_record.validate_record(record)
        self.assertTrue(any("duplicate" in e for e in errors), errors)

    def test_unknown_author(self):
        record = minimal_record()
        record["claims"][0]["author"] = "ghost"
        errors = council_record.validate_record(record)
        self.assertTrue(any("ghost" in e for e in errors), errors)

    def test_absent_participant_cannot_author_claim(self):
        record = minimal_record()
        record["participants"].append(
            {"id": "c", "name": "C", "role": "seat", "status": "absent"})
        record["claims"][0]["author"] = "c"
        errors = council_record.validate_record(record)
        self.assertTrue(any("absent" in e for e in errors), errors)

    def test_absent_participant_cannot_object(self):
        record = minimal_record()
        record["participants"].append(
            {"id": "c", "name": "C", "role": "seat", "status": "dropped"})
        record["objections"][0]["author"] = "c"
        errors = council_record.validate_record(record)
        self.assertTrue(any("dropped" in e for e in errors), errors)

    def test_dangling_evidence_reference(self):
        record = minimal_record()
        record["claims"][0]["evidence_ids"] = ["nope"]
        errors = council_record.validate_record(record)
        self.assertTrue(any("nope" in e for e in errors), errors)

    def test_dangling_objection_target(self):
        record = minimal_record()
        record["objections"][0]["target_claim_id"] = "nope"
        errors = council_record.validate_record(record)
        self.assertTrue(any("target_claim_id" in e for e in errors), errors)

    def test_decided_needs_basis_claims(self):
        record = minimal_record()
        record["decision"]["based_on_claim_ids"] = []
        errors = council_record.validate_record(record)
        self.assertTrue(any("based_on_claim_ids" in e for e in errors), errors)

    def test_disagreement_needs_two_positions(self):
        record = minimal_record()
        record["unresolved_disagreements"] = [{
            "id": "d1", "topic": "Taste",
            "positions": [{"participant_id": "a", "position": "Yes"}],
            "why_unresolved": "No data",
        }]
        errors = council_record.validate_record(record)
        self.assertTrue(any("positions" in e for e in errors), errors)

    def test_bad_enum(self):
        record = minimal_record()
        record["claims"][0]["stance"] = "shouting"
        errors = council_record.validate_record(record)
        self.assertTrue(any("stance" in e for e in errors), errors)

    def test_single_participant_rejected(self):
        record = minimal_record()
        record["participants"] = record["participants"][:1]
        record["objections"] = []
        errors = council_record.validate_record(record)
        self.assertTrue(any("at least 2" in e for e in errors), errors)


class ReportTests(unittest.TestCase):
    def test_report_contains_all_sections(self):
        report = council_record.render_report(load_example())
        for heading in ("## Question", "## Constraints", "## Participants",
                        "## Evidence", "## Claims", "## Objections",
                        "## Unresolved disagreements", "## Decision",
                        "### Actions"):
            self.assertIn(heading, report)

    def test_report_names_absent_seat_and_decision(self):
        report = council_record.render_report(load_example())
        self.assertIn("EDITH", report)
        self.assertIn("Absent or dropped seats: EDITH", report)
        self.assertIn("AlmostKit is the repo name", report)
        self.assertIn("does not wake or coordinate external agents", report)

    def test_report_shows_confidence_and_evidence(self):
        report = council_record.render_report(minimal_record())
        self.assertIn("confidence 0.80", report)
        self.assertIn("evidence: ev1", report)


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(TOOLS_DIR / "council_record.py"), *args],
            capture_output=True, text=True, timeout=30)

    def test_cli_validate_example(self):
        result = self.run_cli("validate", str(EXAMPLE))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("OK", result.stdout)

    def test_cli_validate_invalid_record(self):
        record = minimal_record()
        record["claims"][0]["confidence"] = 9
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            result = self.run_cli("validate", str(path))
        self.assertEqual(result.returncode, 1)
        self.assertIn("INVALID", result.stderr)

    def test_cli_report_writes_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.md"
            result = self.run_cli("report", str(EXAMPLE), "-o", str(out))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Council decision report",
                          out.read_text(encoding="utf-8"))

    def test_cli_missing_file_exit_2(self):
        result = self.run_cli("validate", "/nonexistent/record.json")
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
