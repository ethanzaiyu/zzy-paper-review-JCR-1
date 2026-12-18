"""Version and quote checks, including revised text and duplicate anchors."""
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/zzy-paper-review-jcr-1/scripts"))
import verify


class QuoteTest(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.paper = self.root / "paper.md"
        self.paper.write_text("mm mm mm\n\nA   10.4% change at 2 Hz.\n", encoding="utf-8")
        self.source = verify.locate.index(self.paper)
        self.row = ["C1", self.source["sha256"], "L3", "A 10.4% change"]

    def test_quotes(self):
        rows = [self.row, self.row, self.row[:2] + ["L1", "mm mm"],
                self.row[:2] + ["L2", "text"], self.row[:3] + ["10.5%"],
                self.row[:3] + [""], self.row[:3] + ["Hz"]]
        self.assertEqual([r["state"] for r in verify.check(self.source, rows)["anchors"]],
                         ["found", "duplicate_row", "ambiguous_quote", "unknown_locator",
                          "quote_missing", "empty", "short_quote"])

    def test_bad_inputs(self):
        for rows in [[], [["bad"]], [["=1"] + self.row[1:]], [["C1", "x", "L3", "quote"]]]:
            with self.assertRaises(ValueError):
                verify.check(self.source, rows)

    def test_revision(self):
        csvfile, out = self.root / "anchors.csv", self.root / "checked.json"
        with csvfile.open("w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows([verify.COLUMNS, self.row])
        cmd = [sys.executable, verify.__file__, self.paper, csvfile, out]
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
        before = out.read_bytes()
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
        self.assertEqual(out.read_bytes(), before)
        self.paper.write_text(self.paper.read_text(encoding="utf-8") + "revised", encoding="utf-8")
        cmd[-1] = self.root / "new.json"
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 1)
        self.assertEqual(json.loads(cmd[-1].read_bytes())["counts"], {"version_changed": 1})

    def test_truncated_values(self):
        self.assertTrue(verify.split_number("result −10.5%", "10.5%"))
        self.assertTrue(verify.split_number("result 123.45", "23.45"))
        self.assertTrue(verify.split_number("was 123.45", "was 123"))
        self.assertFalse(verify.split_number("at 95% in 2024", "95% in 2024"))


if __name__ == "__main__":
    unittest.main()
