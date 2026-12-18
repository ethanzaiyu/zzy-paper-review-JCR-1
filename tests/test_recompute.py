"""Run from the repository root with python3 tests/test_recompute.py."""
import csv
import hashlib
import json
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/zzy-paper-review-jcr-1/scripts"))
import recompute as rc


class RecomputeTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.source = Path(temp.name) / "input.csv"
        self.out = self.source.parent / "output"

    def evaluate(self, lines):
        self.source.write_text(rc.HEADER + "\n" + lines, encoding="utf-8-sig")
        return rc.run(self.source, self.out)

    def test_all_metrics(self):
        lines = """A,p1,relative_pct,%,%,10,0,1,Q1,80,90
B,p2,pp_change,fraction,pp,10,0,1,Q1,0.80,0.90
C,p3,proportion,count,fraction,0.333,0.001,1,Q1,1,3
D,p4,mean,mm,mm,3.1,0.1,2,a,2,
D,p4,mean,mm,mm,3.1,0.1,2,b,4,
E,p5,sample_sd,mm,mm,1.414,0.001,2,a,2,
E,p5,sample_sd,mm,mm,1.414,0.001,2,b,4,
F,p6,mae,m,m,2,0,2,a,2,1
F,p6,mae,m,m,2,0,2,b,4,7
G,p7,rmse,m,m,2.236,0.001,2,a,2,1
G,p7,rmse,m,m,2.236,0.001,2,b,4,7
H,p8,accuracy_pct,class,%,50,0,2,a,0,0
H,p8,accuracy_pct,class,%,50,0,2,b,1,0"""
        results = self.evaluate(lines)
        self.assertEqual(len(results), 8)
        self.assertEqual([r["result"] for r in results if not r["within_tolerance"]], ["A"])
        self.assertEqual(results[0]["computed"], "12.5")
        self.assertEqual(results[-1]["warnings"], ["constant y"])
        log = json.loads((self.out / "calculations.json").read_text(encoding="utf-8"))
        self.assertEqual(log["input_sha256"], hashlib.sha256(self.source.read_bytes()).hexdigest())
        self.assertEqual(log["results"][-1]["source_lines"], [13, 14])
        with (self.out / "numbers.csv").open(encoding="utf-8") as file:
            rows = list(csv.reader(file))
        self.assertEqual(rows[0], ["location", "reported", "computed", "tolerance"])
        self.assertEqual(rows[1], ["A | p1 [%]", "10", "12.5", "0"])
        with self.assertRaises(FileExistsError):
            self.evaluate(lines)

    def test_constant_sd(self):
        result = self.evaluate("D,p,sample_sd,V,V,0,0,2,l,1,\nD,p,sample_sd,V,V,0,0,2,m,1,")[0]
        self.assertEqual(Decimal(result["computed"]), 0)
        self.assertEqual(result["warnings"], ["constant x"])

    def test_invalid(self):
        repeated = "A,p1,mean,V,V,1,0,2,a,1,"
        for invalid in [
            "", repeated, repeated+"\n"+repeated, repeated+"\nA,p1,mean,V,V,1,0,2,b,1,3",
            repeated+"\nA,p1,mean,mV,mV,1,0,2,b,1,", "A,p,mean,mV,V,1,0,1,a,1,",
            "A,p,unknown,m,m,1,0,1,a,1,", "A,p,sample_sd,m,m,1,0,1,a,1,",
            "A,p,accuracy_pct,class,%,1,0,1,r,1,NaN", "A,p,pp_change,fraction,pp,1,0,1,a,80,90",
            "A,p,relative_pct,V,%,1,0,1,a,0,1", "A,p,proportion,count,fraction,1,0,1,a,2,1",
            "A,p,proportion,count,fraction,1,0,1,a,0,0",
            "A,p,mae,V,V,1,0,1,a,1,", "A,p,mean,m,m,1,-1,1,a,2,",
            "A,p,mean,m,m,1,0,1,a,NaN,", "A,p,mean,m,m,1,0,1,a,1e999,",
            "A,p,mean,m,m,Inf,0,1,a,3,", "=g,p,mean,m,m,1,0,1,a,3,",
        ]:
            with self.subTest(row=invalid):
                with self.assertRaises(ValueError):
                    self.evaluate(invalid)
                self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
