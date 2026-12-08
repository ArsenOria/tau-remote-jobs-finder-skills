"""Verify the remote search brief and bookmark output."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/remote-job-search-links/scripts/build_remote_search.py"


class RemoteSearchTests(unittest.TestCase):
    def run_brief(self, value):
        with tempfile.TemporaryDirectory() as directory:
            brief = Path(directory) / "brief.json"
            brief.write_bytes(value)
            return subprocess.run([sys.executable, str(SCRIPT), str(brief)], capture_output=True)

    def test_exact_example(self):
        actual = self.run_brief((ROOT / "examples/remote-brief.json").read_bytes())
        self.assertEqual(actual.returncode, 0)
        self.assertEqual(actual.stdout, (ROOT / "examples/remote-search-links.md").read_bytes())

    def test_query_and_alias_deduplication(self):
        actual = self.run_brief(json.dumps({
            "roles": ["R&D Analyst", "Data Engineer"], "work_regions": ["US", "United States"],
            "required": ["SQL"], "excluded": ["Lead"],
        }).encode())
        self.assertEqual(actual.returncode, 0)
        rows = [line for line in actual.stdout.decode().splitlines() if "| [Open]" in line]
        self.assertEqual(len(rows), 1)
        link = rows[0].split("[Open](", 1)[1].split(")", 1)[0]
        self.assertEqual(parse_qs(urlsplit(link).query), {
            "keywords": ['("R&D Analyst" OR "Data Engineer") AND "SQL" NOT "Lead"'],
            "location": ["United States"], "f_WT": ["2"],
        })

    def test_unmapped_region_preserves_region_without_fabricated_urls(self):
        actual = self.run_brief(b'{"roles":["Analyst"],"work_regions":["Berlin | Germany"]}')
        self.assertEqual(actual.returncode, 0)
        self.assertIn(b"Berlin \\| Germany", actual.stdout)
        self.assertIn(b"location=Berlin%20%7C%20Germany", actual.stdout)
        self.assertEqual(actual.stdout.count(b"No verified country link"), 2)

    def test_malformed_and_wrong_types(self):
        for value in (b"", b"[]", b"\xff", b'{"roles":[0],"work_regions":["UK"]}',
                      b'{"roles":["Analyst"],"work_regions":[]}',
                      b'{"roles":["Analyst"],"work_regions":["UK"],"excluded":["analyst"]}'):
            with self.subTest(value=value):
                actual = self.run_brief(value)
                self.assertEqual(actual.returncode, 2)
                self.assertIn(b"Error:", actual.stderr)
                self.assertNotIn(b"Traceback", actual.stderr)
