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
