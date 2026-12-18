"""Synthetic offline smoke and regression tests for the private document index."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "skills/zzy-paper-review-jcr-1/scripts/locate.py"
if not SCRIPT.is_file():
    SCRIPT = HERE / "locate.py"
SPEC = importlib.util.spec_from_file_location("locate", SCRIPT)
locate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(locate)


class LocationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def word(self, body, prefix="", macro=False):
        file = self.root / "draft.docx"
        xml = (prefix + '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
               '<w:body>' + body + '</w:body></w:document>')
        with zipfile.ZipFile(file, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("word/document.xml", xml.encode())
            z.writestr("word/comments.xml", "unrelated")
            if macro:
                z.writestr("word/vbaProject.bin", b"sample")
        return file

    def test_word(self):
        path = self.word(
            '<w:p/><w:p><w:r><w:t>10.1234/</w:t></w:r><w:r><w:t>abc</w:t></w:r></w:p>'
            '<w:tbl><w:tr><w:tc><w:p><w:r><w:t>结果</w:t></w:r></w:p></w:tc></w:tr></w:tbl>'
            '<w:p><w:del><w:r><w:t>gone</w:t></w:r></w:del>'
            '<w:ins><w:r><w:t>kept</w:t></w:r></w:ins></w:p>'
        )
        report = locate.index(path)
        self.assertEqual([r["locator"] for r in report["records"]], ["P2", "T1/R1/C1/P1", "P3"])
        self.assertEqual(report["records"][0]["doi_candidates"], ["10.1234/abc"])
        self.assertEqual(report["records"][2]["text"], "kept")
        self.assertTrue(report["warnings"])
        self.assertNotIn("unrelated", str(report))

    def test_reject_unsupported_word_content(self):
        with self.assertRaises(ValueError):
            locate.index(self.word("", '<!DOCTYPE document [<!ENTITY x "example">]>'))
        with self.assertRaises(ValueError):
            locate.index(self.word("", macro=True))
        with patch.object(locate, "MAX_XML", 128), self.assertRaises(ValueError):
            locate.index(self.word("<w:p/>" * 1000))

    def test_private_cli(self):
        path = self.root / "private name.tex"
        source = b"\xef\xbb\xbfhello\r\n\r\n10.1234/abc(3)).\n"
        path.write_bytes(source)
        out = self.root / "index.json"
        cmd = [sys.executable, str(SCRIPT), str(path), str(out)]
        result = subprocess.run(cmd, capture_output=True, check=True)
        self.assertNotIn(b"hello", result.stdout)
        report = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(report["sha256"], hashlib.sha256(source).hexdigest())
        self.assertNotIn(path.name, str(report))
        self.assertEqual(report["records"][1]["locator"], "L3")
        self.assertEqual(report["records"][1]["doi_candidates"], ["10.1234/abc(3)"])
        self.assertEqual(path.read_bytes(), source)
        if os.name == "posix":
            self.assertEqual(out.stat().st_mode & 0o077, 0)
        before = out.read_bytes()
        self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
        self.assertEqual(out.read_bytes(), before)

    def test_empty_and_limits(self):
        path = self.root / "a.md"
        path.write_bytes(b"\n ")
        self.assertTrue(locate.index(path)["warnings"])
        path.write_bytes(b"abc")
        with patch.object(locate, "MAX_INPUT", 2), self.assertRaises(ValueError):
            locate.index(path)
        with patch.object(locate, "MAX_TEXT", 2), self.assertRaises(ValueError):
            locate.index(path)

    @unittest.skipUnless(importlib.util.find_spec("pypdf"), "optional pypdf unavailable")
    def test_pdf(self):
        from pypdf import PdfWriter
        from pypdf.generic import DecodedStreamObject, NameObject, DictionaryObject
        writer = PdfWriter()
        writer.add_blank_page(width=300, height=300)
        page = writer.add_blank_page(width=300, height=300)
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                                 NameObject("/Subtype"): NameObject("/Type1"),
                                 NameObject("/BaseFont"): NameObject("/Helvetica")})
        page[NameObject("/Resources")] = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
        text = DecodedStreamObject()
        text.set_data(b"BT /F1 12 Tf 10 10 Td (10.1234/example) Tj ET")
        page[NameObject("/Contents")] = text
        pdf = self.root / "a.pdf"
        with pdf.open("wb") as stream:
            writer.write(stream)
        report = locate.index(pdf)
        self.assertEqual(report["pages"], 2)
        self.assertIn("p1", report["warnings"][0])
        self.assertEqual(report["records"][0]["locator"], "p2")
        self.assertEqual(report["records"][0]["doi_candidates"], ["10.1234/example"])

    def test_symbols_and_doi(self):
        path = self.word('<w:p><w:r><w:t>12</w:t><w:noBreakHyphen/><w:t>15</w:t>'
                         '<w:sym/><w:t>7</w:t></w:r></w:p>')
        word = locate.index(path)
        self.assertEqual(word["records"][0]["text"], "12‑15\ufffc7")
        self.assertTrue(word["warnings"])
        flags = []
        self.assertEqual(locate.candidates("10.1234/a+b 10.1234/x%20y", flags), ["10.1234/a+b"])
        self.assertTrue(flags)


if __name__ == "__main__":
    unittest.main()
