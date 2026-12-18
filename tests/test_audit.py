"""V2 offline compatibility check."""
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from io import BytesIO

try:
    from openpyxl import load_workbook
except ImportError:
    load_workbook = None

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/zzy-paper-review-jcr-1/scripts"))
import audit


class CompatibilityTest(unittest.TestCase):
    @unittest.skipIf(load_workbook is None, "openpyxl unavailable")
    def test_v2_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            for name, body in {
                "refs":"1,10.1234/a\n2,https://doi.org/10.1234/A\n3,",
                "uses":"p1,1\np2,4",
                "numbers":"a,2,2.1,0.1\nb,2,3,0\nc,2,NaN,0",
                "dimensions":"a,1 2 -3 0 0 0 0,1 2 -3 0 0 0 0\nb,1 0 0 0 0 0 0,0 1 0 0 0 0 0",
                "findings":"M1,C1,P0,p1,=1+1,x,high,recheck,match,open"
            }.items():
                (d / (name+'.csv')).write_text(audit.FIELDS[name]+'\n'+body+'\n',encoding='utf-8')
            with patch.object(audit,'urlopen',side_effect=AssertionError):
                rows = audit.audit(d)
                self.assertTrue([r[2] for r in rows[1:]] == ['syntax only','repeated DOI','no DOI supplied','matched id','unmatched id','not in supplied uses','not in supplied uses','within tolerance','mismatch','invalid input','consistent','mismatch'])
            with patch.object(audit,'urlopen',return_value=BytesIO(json.dumps({'message':{'DOI':'10.1234/a','title':['Example']}}).encode())):
                self.assertTrue(audit.audit(d,True)[1][2:] == ['metadata only','Example'])
            with patch.object(audit,'urlopen',side_effect=OSError):
                self.assertTrue(audit.audit(d,True)[1][2] == 'unverified')
            for ext in ('xlsx','csv'):
                out = d / ('result.'+ext)
                cmd = [sys.executable, audit.__file__, str(d), str(out)]
                subprocess.run(cmd, check=True, capture_output=True)
                self.assertTrue(subprocess.run(cmd,capture_output=True).returncode != 0)
                if ext == 'xlsx':
                    book = load_workbook(out)
                    self.assertTrue(book['Findings']['E2'].data_type == 's' and book['Checks'].max_row == len(rows))
                    book.close()
                else:
                    with out.open(encoding='utf-8-sig') as f:
                        self.assertTrue(list(csv.reader(f)) == rows)


if __name__ == "__main__":
    unittest.main()
