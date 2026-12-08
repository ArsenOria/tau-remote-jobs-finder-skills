"""Verify conservative classification from supplied posting text."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/remote-eligibility-check/scripts/check_remote.py"


def run_check(posting, candidate):
    return subprocess.run([sys.executable, str(SCRIPT), str(posting), str(candidate)], capture_output=True)


class RemoteEligibilityTests(unittest.TestCase):
    def run_posting(self, text, doc):
        with tempfile.TemporaryDirectory() as directory:
            posting, candidate = [Path(directory) / filename for filename in ("post.md", "candidate.json")]
            posting.write_bytes(text)
            candidate.write_text(json.dumps(doc), encoding="utf-8")
            return run_check(posting, candidate)

    def test_exact_example(self):
        result = run_check(ROOT / "examples/remote-posting.md", ROOT / "examples/candidate-location.json")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, (ROOT / "examples/remote-eligibility.md").read_bytes())

    def test_classifies_with_evidence(self):
        for wording, label in [
            ("This role is worldwide remote.", b"Worldwide remote"),
            ("Fully remote in France.", b"Country or region restricted"),
            ("Remote. Four hours of overlap with Eastern Time required.", b"Timezone overlap or working-hours constraint"),
            ("Remote-first. Two days per week in the office.", b"Hybrid or on-site evidence"),
            ("Remote in selected countries.", b"Unclear"),
            ("Remote within Canada except Quebec.", b"Unclear"),
        ]:
            with self.subTest(wording=wording):
                result = self.run_posting(wording.encode(), {"country": "France"})
                self.assertEqual(result.returncode, 0)
                self.assertIn(b"Classification: " + label, result.stdout)
                self.assertIn(wording.split(". ")[-1].encode(), result.stdout)

    def test_state_rule_does_not_infer_work_location(self):
        posting = b"Remote: California or Oregon."
        for candidate, phrase in [
            ({"country": "US", "region": "Oregon"}, b"Matches the extracted location rule"),
            ({"country": "US", "region": "Florida"}, b"Outside the extracted location rule"),
            ({"country": "US"}, b"Confirm the required region"),
        ]:
            with self.subTest(candidate=candidate):
                result = self.run_posting(posting, candidate)
                self.assertIn(phrase, result.stdout)

    def test_worldwide_and_office_claims_need_relevant_evidence(self):
        cases = [
            ("Work from anywhere in the United States.", b"Country or region restricted"),
            ("Fully remote anywhere in the US.", b"Country or region restricted"),
            ("We serve customers worldwide.", b"Unclear"),
            ("Work from anywhere.\nApplicants must be EU residents.", b"Unclear"),
            ("This role is fully remote, not hybrid.", b"Unclear"),
            ("We work with hybrid cloud. This role is fully remote worldwide.", b"Worldwide remote"),
            ("On-site in Amsterdam.", b"Hybrid or on-site evidence"),
            ("This role is remote. Our services overlap.", b"Unclear"),
        ]
        for wording, label in cases:
            with self.subTest(wording=wording):
                result = self.run_posting(wording.encode(), {"country": "Canada"})
                self.assertEqual(result.returncode, 0)
                self.assertIn(b"Classification: " + label, result.stdout)

    def test_place_variants_and_unrelated_only_wording(self):
        cases = [
            ("Work remotely from Canada.", b"Matches the extracted location rule"),
            ("Remote, Canada.", b"Matches the extracted location rule"),
            ("Remote (US only)", b"Outside the extracted location rule"),
            ("Remote (Ontario, Canada)", b"Outside the extracted location rule"),
            ("Fully remote within Canada.\nApply online only.\nFull-time only.", b"Matches the extracted location rule"),
            ("This role is remote.\nCanada only.", b"Matches the extracted location rule"),
            ("Fully remote in the United States, France, or Canada.", b"Matches the extracted location rule"),
        ]
        for wording, comparison in cases:
            with self.subTest(wording=wording):
                result = self.run_posting(wording.encode(), {"country": "Canada", "region": "Quebec"})
                self.assertEqual(result.returncode, 0)
                self.assertIn(b"Classification: Country or region restricted", result.stdout)
                self.assertIn(comparison, result.stdout)

    def test_schedule_and_location_can_both_apply(self):
        result = self.run_posting(
            b"Remote within Canada. Core hours run until 3 pm Eastern Time.", {"country": "Canada"}
        )
        self.assertIn(b"Matches the extracted location rule", result.stdout)
        self.assertIn(b"Working hours: Requirement found", result.stdout)

    def test_bad_input_gives_plain_error(self):
        for posting, candidate in [
            (b"", {"country": "Canada"}), (b"\xff", {"country": "Canada"}),
            (b"Remote", {"country": ""}), (b"Remote", {"country": "UK", "region": "California"}),
        ]:
            with self.subTest(candidate=candidate):
                result = self.run_posting(posting, candidate)
                self.assertEqual(result.returncode, 2)
                self.assertIn(b"Error:", result.stderr)
                self.assertNotIn(b"Traceback", result.stderr)
