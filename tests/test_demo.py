import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class DemoTest(unittest.TestCase):
    def test_offline_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            demo = Path(__file__).resolve().parents[1] / "examples/demo.py"
            cmd = [sys.executable, "-B", demo, out]
            if importlib.util.find_spec("openpyxl"):
                cmd.append("--excel")
            run = subprocess.run(cmd, capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(json.loads((out / "quotes.json").read_bytes())["counts"], {"found": 9})
            metrics = json.loads((out / "data/calculations.json").read_bytes())["results"]
            self.assertEqual(float(metrics[0]["computed"]), 12.5)
            if "--excel" in cmd:
                import openpyxl
                wb = openpyxl.load_workbook(out / "review.xlsx")
                self.assertEqual(wb.sheetnames, ["Findings", "Checks", "Coverage", "Citations"])
                self.assertEqual(wb["Citations"]["D3"].value, "contradicts")
                self.assertEqual(wb["Findings"].max_row, 4)
                wb.close()
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
