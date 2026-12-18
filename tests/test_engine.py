"""Offline regressions. Run with python3 tests/test_engine.py anywhere."""
import csv
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "skills/zzy-paper-review-jcr-1/scripts"))
import audit


class EngineTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        offline = patch.object(audit, "urlopen", side_effect=AssertionError("unexpected network"))
        offline.start()
        self.addCleanup(offline.stop)

    def table(self, name, *rows):
        path = self.folder / (name + ".csv")
        with path.open("w", newline="", encoding="utf-8-sig") as stream:
            writer = csv.writer(stream)
            writer.writerow(audit.FIELDS[name].split(","))
            writer.writerows(rows)

    def cli(self, output, ok=True):
        result = subprocess.run([sys.executable, "-B", audit.__file__, str(self.folder),
                                 str(self.folder / output)], capture_output=True)
        self.assertEqual(result.returncode, 0 if ok else 2, result.stderr)

    def test_v2(self):
        self.table("refs", ("1", "10.1234/a"), ("2", "https://doi.org/10.1234/A"), ("3", ""))
        self.table("uses", ("p1", "1"), ("p2", "4"))
        self.table("numbers", ("a", "2", "2.1", "0.1"), ("b", "2", "3", "0"), ("c", "2", "NaN", "0"))
        x, y = "1 2 -3 0 0 0 0", "1 2 -4 0 0 0 0"
        self.table("dimensions", ("a", x, x), ("b", x, y))
        self.assertEqual([r[2] for r in audit.audit(self.folder)[1:]], [
            "syntax only", "repeated DOI", "no DOI supplied", "matched id", "unmatched id",
            "not in supplied uses", "not in supplied uses", "within tolerance", "mismatch",
            "invalid input", "consistent", "mismatch"])

    def test_partial_inputs(self):
        self.table("uses", ("p1", "A"), ("p2", ""))
        for _ in range(2):
            self.assertEqual([r[2] for r in audit.audit(self.folder)[1:]], ["not assessed", "missing id"])
            self.table("refs")
        self.table("refs", ("A", ""), ("A", ""), ("", "10.1234/other"))
        statuses = [r[2] for r in audit.audit(self.folder, True)[1:]]
        self.assertIn("ambiguous id", statuses)
        self.assertEqual(statuses.count("missing id"), 2)
        self.table("uses")
        self.assertNotIn("not in supplied uses", [r[2] for r in audit.audit(self.folder)[1:]])

    def test_decimal_and_vector(self):
        for value in ["1e9999999", "1_2", "sNaN", "Inf", ".", ""]:
            self.assertEqual(audit.compare([value, "1", "1"])[0], "invalid input")
        self.assertEqual(audit.compare(["1", "2", "-1"])[0], "invalid input")
        self.assertEqual(audit.compare(["1", "-1e-90", "1"])[0], "mismatch")
        self.assertEqual(audit.compare([".1", ".3", "2e-1"])[0], "within tolerance")
        self.assertIsNone(audit.vector("1 2 3 4 5 6 7 8"))
        self.assertIsNone(audit.vector("1_2 2 3 4 5 6 7"))

    def test_findings(self):
        row = ("F1", "C1", "P7", "§3", "note", "what", "low", "fix", "", "open")
        self.table("findings", row, row)
        statuses = [r[2] for r in audit.audit(self.folder)[1:]]
        self.assertEqual(statuses, ["missing fields", "duplicate id", "invalid priority"] * 2)

    def test_remote(self):
        self.table("refs", ("1", "doi:10.1234/A"), ("2", "10.1234/a"),
                   ("3", "10.1234/a?token=foo"), ("4", "10.1234/B"))
        reply = io.BytesIO(b'{"message":{"DOI":"10.1234/A","title":["Example"]}}')
        with patch.object(audit, "urlopen", side_effect=[reply, OSError]) as calls, \
                patch.object(audit.time, "sleep") as sleep:
            rows = audit.audit(self.folder, True)
            self.assertEqual([r[2] for r in rows[1:]], ["metadata only", "repeated DOI",
                                                       "check syntax", "unverified"])
            self.assertIn("Example", rows[1][-1])
            self.assertEqual(calls.call_count, 2)
            self.assertEqual(calls.call_args_list[0].args[0], "https://api.crossref.org/works/10.1234%2Fa")
            sleep.assert_called_once()

    def test_paused_batch(self):
        self.table("refs", ("1", "10.1234/a"), ("2", "10.1234/b"))
        err = HTTPError("https://api.crossref.org/", 429, "limit", {}, io.BytesIO())
        with patch.object(audit, "urlopen", side_effect=err) as calls:
            rows = audit.audit(self.folder, True)
            calls.assert_called_once()
            self.assertIn("HTTP 429", rows[1][-1])
            self.assertIn("batch paused", rows[2][-1])

    def test_metadata_mismatch(self):
        with patch.object(audit, "urlopen", return_value=io.BytesIO(b'{"message":{"DOI":"10.1234/b"}}')):
            self.assertEqual(audit.lookup("10.1234/a")[0], "unverified")

    def test_csv(self):
        self.table("uses", ("\ufeff=cmd()", "-1"), ("@foo", "+1"))
        self.cli("report.csv")
        path = self.folder / "report.csv"
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.reader(stream))[1:]
        for row in rows:
            self.assertTrue(row[1].startswith("'") and row[3].startswith("'"))
        self.cli("report.csv", False)
        self.cli("refs.csv", False)

    def test_malformed(self):
        self.table("refs", ("only_one_cell",))
        self.cli("out.csv", False)
        self.assertFalse((self.folder / "out.csv").exists())
        self.table("refs")
        self.cli("out.csv", False)

    def test_excel(self):
        try:
            from openpyxl import load_workbook
        except ImportError:
            self.skipTest("openpyxl unavailable")
        self.table("findings", ("M1", "C1", "P1", "p1", "=1+1", "#N/A", "high", "fix", "ok", "open"))
        self.cli("out.csv", False)
        self.cli("out.xlsx")
        book = load_workbook(self.folder / "out.xlsx")
        self.assertEqual(book.sheetnames, ["Findings", "Checks", "Coverage"])
        for address in ("E2", "F2"):
            self.assertEqual(book["Findings"][address].data_type, "s")
        self.assertEqual(book["Findings"]["E2"].value, "=1+1")
        self.assertEqual(book["Coverage"]["B2"].value, "absent")
        self.assertEqual(book["Coverage"]["B6"].value, "supplied")
        book.close()


if __name__ == "__main__":
    unittest.main()
