import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from opencc import OpenCC

from export_simplified_reading import CORPUS, convert_reading


SCRIPT = Path(__file__).with_name("export_simplified_reading.py")


class SimplifiedReadingTests(unittest.TestCase):
    def test_contextual_and_print_variants(self):
        convert = OpenCC("t2s.json").convert
        self.assertEqual(
            convert_reading("乾薑、乾卦、黃栢、脇痛、脉芤而濇、澁、𤣥，&KR1792;。", convert),
            "干姜、乾卦、黄柏、胁痛、脉芤而涩、涩、𤣥，&KR1792;。",
        )

    def test_case_reading_index_covers_fixed_roster(self):
        research = SCRIPT.parent
        reading = research / "simplified_reading"
        with (research / "samples" / "manifest_160_v1.csv").open(encoding="utf-8", newline="") as src:
            expected = {row["case_id"] for row in csv.DictReader(src)}
        with (reading / "progress.csv").open(encoding="utf-8", newline="") as src:
            rows = list(csv.DictReader(src))
        self.assertEqual(len(rows), len(expected))
        self.assertEqual({row["case_id"] for row in rows}, expected)

        pending = (reading / "pending.md").read_text(encoding="utf-8")
        pending_ids = set(re.findall(r"^## \[([^\]]+)\]", pending, re.MULTILINE))
        self.assertEqual(pending_ids, {row["case_id"] for row in rows if int(row["pending_terms"])})
        self.assertEqual(len(re.findall(r"^- ", pending, re.MULTILINE)), sum(int(row["pending_terms"]) for row in rows))

        for row in rows:
            with self.subTest(case_id=row["case_id"]):
                path = (reading / row["reading_file"]).resolve()
                self.assertTrue(path.is_relative_to(research.resolve()))
                self.assertEqual(path.stem, row["case_id"])
                self.assertTrue(path.is_file())
                self.assertEqual((row["draft_generated"], row["case_review_completed"]), ("true", "true"))

    def test_full_exports_preserve_ids_source_and_missing_markers(self):
        digest = hashlib.sha256(CORPUS.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            for scope, count, markers in (("source", 5361, 7), ("cases", 1532, 3)):
                with self.subTest(scope=scope):
                    output, audit_file = path / "reading.md", path / "audit.json"
                    subprocess.run([
                        sys.executable, str(SCRIPT), "--scope", scope,
                        "--output", str(output), "--audit", str(audit_file),
                    ], check=True, capture_output=True, text=True)
                    reading = output.read_text(encoding="utf-8")
                    audit = json.loads(audit_file.read_text(encoding="utf-8"))
                    ids = re.findall(r"^### (XJ-[^\s〔]+)", reading, re.MULTILINE)
                    self.assertEqual(len(ids), count)
                    self.assertEqual(len(set(ids)), count)
                    self.assertEqual(audit["source_sha256"], digest)
                    self.assertEqual(len(audit["unresolved_source_markers"]), markers)
                    self.assertEqual(reading.count("〔缺字待辨：KR"), markers)
                    self.assertEqual(audit["review_status"], "machine_draft_requires_contextual_review")
        self.assertEqual(hashlib.sha256(CORPUS.read_bytes()).hexdigest(), digest)
