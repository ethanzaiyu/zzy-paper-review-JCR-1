import unittest
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/zzy-paper-review-jcr-1/scripts"))
import audit


class SupportTest(unittest.TestCase):
    def states(self, uses, rows, ids=("1", "2")):
        return [x[2] for x in audit.check_support(uses, rows, Counter(ids))]

    def test_one_paper_multiple_uses(self):
        uses = [("A", "1"), ("B", "1"), ("C", "2")]
        rows = [["A", "1", "abstract", "direct", "p1", "lab"],
                ["B", "1", "abstract", "contradicts", "p1", "field"],
                ["C", "2", "metadata", "direct", "", "title only"]]
        self.assertEqual(self.states(uses, rows), ["reviewer: direct", "reviewer: contradicts",
                                                  "insufficient access"])
        self.assertEqual(self.states(uses, rows[:1]).count("missing assessment"), 2)

    def test_counts_and_missing(self):
        uses = [("A", "1")]
        row = ["A", "1", "full", "direct", "p2", "x"]
        self.assertEqual(self.states([], [row]), ["inventory incomplete"])
        self.assertEqual(self.states(uses * 2, [row]), ["ambiguous occurrence"])
        self.assertEqual(self.states(uses, [row] * 2), ["ambiguous occurrence"] * 2)
        self.assertEqual(self.states(uses, [row], ("1", "1")), ["reference unresolved"])
        self.assertEqual(self.states(uses, [row[:4]+["", "note"]]), ["missing source locator"])
        self.assertEqual(self.states(uses, [row[:2]+["metadata", "indeterminate", "", "title"]]),
                         ["reviewer: indeterminate"])

    def test_duplicate_instance(self):
        data = dict.fromkeys(audit.FIELDS)
        data.update(refs=[("1", "")], uses=[["L1", "1"], ["L1", "1"]])
        rows = audit.inspect_data(data, False)
        self.assertEqual([r[2] for r in rows if r[0] == "citation"],
                         ["ambiguous occurrence", "ambiguous occurrence"])


if __name__ == "__main__":
    unittest.main()
