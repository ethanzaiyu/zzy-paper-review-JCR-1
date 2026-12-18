"""Build a private, version-specific text index without executing document content."""
import argparse
import hashlib
import io
import json
import os
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

MAX_INPUT = 32 * 1024 * 1024
MAX_XML = 12 * 1024 * 1024
MAX_TEXT = 8 * 1024 * 1024
MAX_RECORDS = 100_000
DOI = re.compile(r"(?<![0-9A-Za-z])10\.[0-9]{4,9}/[-._;()/:A-Za-z0-9+]+")
WORD = {
    "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}",
    "{http://purl.oclc.org/ooxml/wordprocessingml/main}",
}


def candidates(text, warnings=None):
    """Keep occurrences in order. Never fetch, verify, or silently join broken strings."""
    found = []
    for match in DOI.finditer(text):
        tail = text[match.end():match.end()+1]
        if tail and not tail.isspace() and tail not in ',，。；：“”‘’、》）】］]}>"\'':
            note = "Unsupported DOI boundary. Check identifiers in the source."
            if warnings is not None and note not in warnings:
                warnings.append(note)
            continue
        token = match.group().rstrip(".,;:")
        extra = token.count(")") - token.count("(")
        if extra > 0 and token.endswith(")"):
            trailing = len(token) - len(token.rstrip(")"))
            token = token[:-min(extra, trailing)]
        if not token.endswith("/"):
            found.append(token)
    return found


def docx_rows(data, report):
    report["limitations"].append(
        "DOCX main body only. P and T are separate one-based paragraph and table counts. "
        "R and C count XML rows and cells, not visual positions. Blank paragraphs retain "
        "their ordinal but have no record. Formatting, numbering, fields, equations, drawings, "
        "comments, notes, headers, footers and revision history may be absent. Verify in Word."
    )
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        entries = archive.infolist()
        if (len(entries) > 4096 or len({e.filename for e in entries}) != len(entries)
                or any(e.flag_bits & 1 or 'vbaproject' in e.filename.lower() for e in entries)):
            raise ValueError("Unsupported, encrypted, macro-bearing or ambiguous DOCX archive")
        try:
            main = archive.getinfo('word/document.xml')
        except KeyError:
            raise ValueError("Missing DOCX main document") from None
        if (main.file_size > MAX_XML or main.compress_type not in
                (zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED)):
            raise ValueError("Unsupported DOCX compression or size")
        # Never extract archive paths or open embedded objects or external resources.
        with archive.open(main) as source:
            xml = source.read(MAX_XML + 1)
    if len(xml) > MAX_XML:
        raise ValueError("DOCX XML exceeds the size limit")
    text = xml.decode("utf-8-sig")
    if "\x00" in text or re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", text, re.I):
        raise ValueError("Unsupported XML encoding or prohibited declaration")
    root = ET.fromstring(text)
    ns = next((n for n in WORD if root.tag == n + "document"), None)
    if not ns or root.find(ns + "body") is None:
        raise ValueError("Invalid DOCX main document")
    flags = report["warnings"]
    skip = {ns + t for t in ("del", "moveFrom", "drawing", "pict", "object", "txbxContent")}
    special = {ns + "tab": "\t", ns + "br": "\n", ns + "cr": "\n"}
    special.update({ns + "noBreakHyphen": "‑", ns + "softHyphen": "\u00ad",
                    ns + "ptab": "\t"})
    markers = {ns + tag for tag in ("sym", "footnoteReference", "endnoteReference",
                                     "separator", "continuationSeparator")}
    tags = {ns + t: loc for t, loc in (("p", "P"), ("tbl", "T"), ("tr", "R"), ("tc", "C"))}

    def paragraph(node, depth=0):
        if depth > 64:
            raise ValueError("DOCX paragraph exceeds nesting limit")
        if node.tag in skip or not node.tag.startswith(ns):
            yield " "
        elif node.tag in markers:
            note = "Symbols or note markers replaced with U+FFFC. Check rendered document."
            if note not in flags:
                flags.append(note)
            yield "\ufffc"
        elif node.tag == ns + "t":
            yield node.text or ""
        elif node.tag in special:
            yield special[node.tag]
        elif node.tag == ns + "r" and node.find(ns + "rPr/" + ns + "vertAlign") is not None:
            note = "Raised or lowered text delimited by spaces. Check exponents and notes."
            if note not in flags:
                flags.append(note)
            yield " "
            for child in node:
                yield from paragraph(child, depth + 1)
            yield " "
        else:
            for child in node:
                yield from paragraph(child, depth + 1)

    def walk(container, prefix="", depth=0):
        if depth > 32:
            raise ValueError("DOCX body exceeds nesting limit")
        counters = {}
        for child in container:
            key = tags.get(child.tag)
            if not key:
                if not child.tag.endswith(("Pr", "}tblGrid")) and "Unsupported structural elements skipped" not in flags:
                    flags.append("Unsupported structural elements skipped")
                continue
            counters[key] = counters.get(key, 0) + 1
            here = f"{prefix}{key}{counters[key]}"
            if key == "P":
                yield here, "".join(paragraph(child))
            else:
                yield from walk(child, here + "/", depth + 1)

    kinds = {e.tag for e in root.iter()}
    if kinds & (skip | {ns + "ins", ns + "moveTo", ns + "fldChar", ns + "fldSimple"}) or any(
            k.endswith(("}oMath", "}AlternateContent")) for k in kinds):
        flags.append("Check revisions, field results or non-text elements in the rendered document")
    yield from walk(root.find(ns + "body"))


def pdf_rows(data, report):
    try:
        import pypdf
    except ImportError:
        raise ValueError("PDF requires the optional pypdf package") from None
    report["limitations"].append(
        "PDF physical pages are one-based. Text layer only, no OCR. "
        "Reading order, equations, tables and page labels require visual verification."
    )
    report["extractor"] = "pypdf " + pypdf.__version__
    reader = pypdf.PdfReader(io.BytesIO(data), strict=True)
    if reader.is_encrypted:
        raise ValueError("Encrypted PDF is unsupported")
    if len(reader.pages) > 1000:
        raise ValueError("PDF exceeds 1000 pages")
    report["pages"] = len(reader.pages)
    for i, page in enumerate(reader.pages, 1):
        try:
            text = page.extract_text() or ""
        except Exception as exc:
            report["warnings"].append(f"p{i} extraction failed ({type(exc).__name__})")
            continue
        if not text.strip():
            report["warnings"].append(f"p{i} has no extractable text")
        yield f"p{i}", text


def index(path):
    fmt = path.suffix.lower().lstrip(".")
    if fmt not in ("docx", "pdf", "txt", "md", "tex") or not path.is_file():
        raise ValueError("Expected a local DOCX, PDF, TXT, MD or TEX file")
    with path.open("rb") as src:
        data = src.read(MAX_INPUT + 1)
    if len(data) > MAX_INPUT:
        raise ValueError("Input exceeds 32 MiB")
    report = {
        "sha256": hashlib.sha256(data).hexdigest(), "format": fmt,
        "limitations": [
            "Private text. Locators apply only to this digest and extraction method. "
            "DOI candidates may be incomplete or spurious. Check originals before use."
        ],
        "warnings": [], "records": []
    }
    if fmt == "docx":
        rows = docx_rows(data, report)
    elif fmt == "pdf":
        rows = pdf_rows(data, report)
    else:
        report["limitations"].append(
            "UTF-8 nonblank source lines. Includes comments, markup and commands. "
            "No expansion, execution, rendering or linked file access."
        )
        decoded = data.decode("utf-8-sig")
        if "\x00" in decoded:
            raise ValueError("Expected UTF-8 plain text")
        rows = ((f"L{i}", line) for i, line in enumerate(io.StringIO(decoded, newline=None), 1))
    total = 0
    for locator, text in rows:
        text = text.strip()
        if not text:
            continue
        total += len(text)
        if total > MAX_TEXT or len(report["records"]) >= MAX_RECORDS:
            raise ValueError("Text or record limit exceeded. Index a smaller source.")
        report["records"].append(
            dict(locator=locator, text=text, doi_candidates=candidates(text, report["warnings"]))
        )
    if not report["records"]:
        report["warnings"].append("No text extracted. Review the original visually.")
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    if args.output.suffix.lower() != ".json" or args.output.exists():
        ap.error("Choose a new private .json output path")
    try:
        result = index(args.input)
        with open(args.output, "x", encoding="utf-8", opener=lambda p, f: os.open(p, f, 0o600)) as dest:
            json.dump(result, dest, ensure_ascii=False, indent=2)
            dest.write("\n")
    except (ValueError, OSError, ET.ParseError, zipfile.BadZipFile) as exc:
        ap.error(str(exc))
    except Exception as exc:
        ap.error(f"Could not index source ({type(exc).__name__})")
    print(f"{len(result['records'])} records, {len(result['warnings'])} warnings")


if __name__ == "__main__":
    main()
