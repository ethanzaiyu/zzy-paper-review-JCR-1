"""Audit reviewer-prepared CSVs. Offline by default. Python 3.9+."""
import argparse
import csv
import json
import os
import re
import sys
import time
from collections import Counter
from decimal import Decimal, DecimalException, localcontext
from http.client import HTTPException
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, Request, build_opener

FIELDS = {
    "refs": "id,doi",
    "uses": "location,id",
    "numbers": "location,reported,computed,tolerance",
    "dimensions": "location,left,right",
    "findings": "id,claim,priority,location,evidence,impact,confidence,action,acceptance,status",
    "citations": "location,id,access,support,source_location,reason",
}
BAD_XML = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")
# Deliberately conservative. Excluded legacy/Unicode identifiers require manual review.
DOI = re.compile(r"10\.[0-9]{4,9}/[-._;()/:a-z0-9+]+")
DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?")


def read(folder, kind):
    path = folder / (kind + ".csv")
    if not path.exists():
        return None
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{path}: expected a regular file")
    header = FIELDS[kind].split(",")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, None) != header:
            raise ValueError(f"{path}: expected {FIELDS[kind]}")
        data = []
        for row in rows:
            if not row:
                continue
            if len(row) != len(header) or any(BAD_XML.search(v) for v in row):
                raise ValueError(f"{path}: malformed row {rows.line_num}")
            data.append([v.strip() for v in row])
        return data


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def urlopen(url, timeout):
    req = Request(url, headers={"User-Agent": "ZZY-Paper-Review/3.0 (metadata check)"})
    return build_opener(NoRedirect).open(req, timeout=timeout)


def lookup(doi):
    """Resolve one vetted public DOI. Never send local document text."""
    if len(doi) > 255 or not DOI.fullmatch(doi):
        return "unverified", "manual syntax check"
    try:
        with urlopen("https://api.crossref.org/works/" + quote(doi, safe=""), timeout=10) as r:
            payload = r.read(2_000_001)
        if len(payload) > 2_000_000:
            return "unverified", "response too large"
        record = json.loads(payload)["message"]
        if record["DOI"].lower() != doi:
            return "unverified", "returned DOI differs"
        titles = record.get("title")
        title = titles[0] if isinstance(titles, list) and titles else ""
        title = BAD_XML.sub(" ", title) if isinstance(title, str) else ""
        return "metadata only", title[:2000]
    except HTTPError as err:
        err.close()
        return "unverified", f"HTTP {err.code}"
    except (OSError, HTTPException):
        return "unverified", "network unavailable"
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, RecursionError):
        return "unverified", "invalid response"


def compare(values):
    """Exact decimal subtraction with bounded exponents and coefficient lengths."""
    if not all(len(v) <= 256 and DECIMAL.fullmatch(v) for v in values):
        return "invalid input", "expected three finite decimal values"
    try:
        a, b, tol = map(Decimal, values)
        if tol < 0 or any(abs(v.as_tuple().exponent) > 10000 for v in (a, b, tol)):
            return "invalid input", "negative tolerance or unsupported exponent"
        with localcontext() as ctx:
            ctx.prec = 257 + abs(a.as_tuple().exponent - b.as_tuple().exponent)
            delta = abs(a - b)
        return ("within tolerance" if delta <= tol else "mismatch"), f"abs_error={delta}"
    except DecimalException:
        return "invalid input", "decimal out of range"


def vector(s):
    parts = s.split()
    if len(parts) == 7 and all(re.fullmatch(r"[+-]?[0-9]{1,12}", p) for p in parts):
        return tuple(map(int, parts))
    return None


def check_support(uses, annotations, ids):
    """Cross-check reviewer labels without guessing semantic support."""
    allowed_access = {"full", "excerpt", "abstract", "metadata", "unavailable"}
    support = {"direct", "partial", "contradicts", "unrelated", "indeterminate"}
    declared = Counter((loc, key) for loc, key in uses if loc and key)
    annotated = Counter((r[0], r[1]) for r in annotations)
    for loc, key in declared:
        if (loc, key) not in annotated:
            yield ["support", loc, "missing assessment", key]
    for i, (loc, key, access, label, source, reason) in enumerate(annotations, 1):
        pair = (loc, key)
        if not loc or not key or not reason:
            state = "missing fields"
        elif annotated[pair] > 1 or declared[pair] > 1:
            state = "ambiguous occurrence"
        elif declared and pair not in declared:
            state = "unlisted occurrence"
        elif ids and ids[key] != 1:
            state = "reference unresolved"
        elif access not in allowed_access or label not in support:
            state = "invalid classification"
        elif access in {"metadata", "unavailable"} and label != "indeterminate":
            state = "insufficient access"
        elif access not in {"metadata", "unavailable"} and not source:
            state = "missing source locator"
        elif not declared or not ids:
            state = "inventory incomplete"
        else:
            state = "reviewer: " + label
        yield ["support", loc or f"row {i}", state,
               f"{key} | {access} | {label} | {source} | {reason}"]


def inspect_data(data, online):
    results = [["check", "location/id", "status", "detail"]]
    refs, uses = data["refs"] or [], data["uses"] or []
    ids = Counter(key for key, _ in refs if key)
    used, seen = set(), {}
    last_call, paused = None, False
    for row, (key, raw) in enumerate(refs, 1):
        if not key:
            results.append(["reference", f"row {row}", "missing id", "DOI not queried"])
            continue
        if ids[key] > 1:
            results.append(["reference", key, "duplicate id", f"row {row} of supplied data"])
        doi = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", raw.lower())
        if not raw:
            status, detail = "no DOI supplied", ""
        elif len(doi) > 255 or not DOI.fullmatch(doi):
            status, detail = "check syntax", raw
        elif doi in seen:
            status, detail = "repeated DOI", f"{doi} (first id {seen[doi]})"
        else:
            seen[doi] = key
            status, detail = "syntax only", doi
            if online and paused:
                status, detail = "unverified", f"{doi} | batch paused"
            elif online:
                if last_call is not None:
                    time.sleep(max(0, 1 - (time.monotonic() - last_call)))
                last_call = time.monotonic()
                status, info = lookup(doi)
                detail = info if status == "metadata only" else f"{doi} | {info}"
                paused = status == "unverified" and info not in (
                    "HTTP 404", "returned DOI differs", "response too large"
                )
        results.append(["DOI", key, status, detail])
    occurrences = Counter(map(tuple, uses))
    for row, (loc, key) in enumerate(uses, 1):
        if not key or not loc:
            state = "missing id" if not key else "missing location"
        elif occurrences[loc, key] > 1:
            state = "ambiguous occurrence"
        elif not ids:
            state = "not assessed"
        elif ids[key] > 1:
            state = "ambiguous id"
        else:
            state = "matched id" if key in ids else "unmatched id"
        if key:
            used.add(key)
        results.append(["citation", loc or f"row {row}", state, key])
    if data.get("citations") is not None:
        results.extend(check_support(uses, data["citations"], ids))
    if used:
        for key in sorted(set(ids) - used):
            results.append(["citation", key, "not in supplied uses", ""])
    for row, (loc, *values) in enumerate(data["numbers"] or [], 1):
        status, detail = compare(values) if loc else ("missing location", "")
        results.append(["number", loc or f"row {row}", status,
                        "reported={} computed={} tolerance={} {}".format(*values, detail)])
    for row, (loc, left, right) in enumerate(data["dimensions"] or [], 1):
        a, b = vector(left), vector(right)
        status = "invalid input" if None in (a, b) else "consistent" if a == b else "mismatch"
        results.append(["dimension", loc or f"row {row}", status if loc else "missing location",
                        left + " vs " + right])
    findings = data["findings"] or []
    counts = Counter(f[0] for f in findings)
    for row, values in enumerate(findings, 1):
        key, _, priority = values[:3]
        missing = [name for name, v in zip(FIELDS["findings"].split(","), values) if not v]
        for issue, detail in [("missing fields", ", ".join(missing)),
                              ("duplicate id", key if counts[key] > 1 else ""),
                              ("invalid priority", priority if priority not in ("P0", "P1", "P2", "P3") else "")]:
            if detail:
                results.append(["finding", key or f"row {row}", issue, detail])
    return results


def load(folder):
    return {kind: read(folder, kind) for kind in FIELDS}


def audit(folder, online=False):
    return inspect_data(load(folder), online)


def coverage(data, checks):
    rows = [["source", "state", "count"]]
    for kind, records in data.items():
        state = "absent" if records is None else "supplied" if records else "empty"
        rows.append([kind + ".csv", state, str(len(records or []))])
    counts = Counter((kind, status) for kind, _, status, _ in checks[1:])
    rows.extend([kind, status, str(count)] for (kind, status), count in sorted(counts.items()))
    return rows


def safe(value):
    # Neutralize spreadsheet formulas, including hidden leading whitespace and BOM.
    if re.match(r"^[\s\ufeff\u200b]*[=+@＝＋＠－-]", value):
        return "'" + value
    return value


def workbook(tables):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    book = Workbook()
    book.remove(book.active)
    for name, rows in tables:
        ws = book.create_sheet(name)
        if len(rows) > 1048576:
            raise ValueError("Too many rows for Excel")
        for row in rows:
            if any(len(v.encode("utf-16-le")) > 65534 for v in row):
                raise ValueError("Excel cell exceeds 32,767 characters. Shorten the input.")
            ws.append(row)
        for cells in ws.iter_rows():
            for cell in cells:
                cell.data_type = "s"  # Preserve text, even formulas and error-like strings.
                cell.alignment = Alignment(wrap_text=True, vertical="top")
                if cell.row == 1:
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill("solid", fgColor="17365D")
        ws.sheet_view.showGridLines = False
        ws.row_dimensions[1].height = 23
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.print_title_rows = "1:1"
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = min(60, max(16, max(len(c.value)*1.6 for c in col)))
        colors = {"P0": "FFDEDC", "P1": "FFEBCC", "P2": "DCEBFF", "P3": "DCF5EA",
                  "mismatch": "FFDEDC", "insufficient access": "FFEBCC",
                  "reviewer: contradicts": "FFDEDC", "within tolerance": "DCF5EA"}
        for row in ws.iter_rows(min_row=2):
            lines = 1
            for cell in row:
                if cell.row % 2 == 0:
                    cell.fill = PatternFill("solid", fgColor="EFF5FA")
                if name in ("Checks", "Findings") and cell.column == 3 and cell.value in colors:
                    cell.fill = PatternFill("solid", fgColor=colors[cell.value])
                    cell.font = Font(bold=True, color="17365D")
                width = max(10, int(ws.column_dimensions[cell.column_letter].width) - 3)
                lines = max(lines, sum(1 + len(part.encode("utf-8")) // width
                                       for part in cell.value.split("\n")))
            ws.row_dimensions[row[0].row].height = min(400, 17 * lines + 6)
    buf = BytesIO()
    book.save(buf)
    return buf.getvalue()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--crossref", action="store_true", help="Send only vetted public DOIs to Crossref")
    args = p.parse_args()
    output = args.output
    if output.exists() or output.is_symlink() or not output.parent.is_dir():
        p.error("Choose a new output path in an existing directory")
    if output.suffix.lower() not in (".csv", ".xlsx"):
        p.error("Output must be .csv or .xlsx")
    if output.resolve() in {(args.folder / (k + ".csv")).resolve() for k in FIELDS}:
        p.error("Output would become an input file")
    try:
        data = load(args.folder)
        if not any(data.values()):
            p.error("No input records in supported CSVs")
        if output.suffix.lower() == ".xlsx":
            import openpyxl  # Fail before any network call if dependency is unavailable.
        checks = inspect_data(data, args.crossref)
        summary = coverage(data, checks)
        if output.suffix.lower() == ".csv":
            if len(checks) == 1:
                p.error("No check rows. For findings alone, choose .xlsx.")
            with open(output, "x", encoding="utf-8-sig", newline="",
                      opener=lambda p, f: os.open(p, f, 0o600)) as stream:
                csv.writer(stream, quoting=csv.QUOTE_ALL).writerows(map(safe, row) for row in checks)
        else:
            findings = [FIELDS["findings"].split(",")] + (data["findings"] or [])
            sheets = [("Findings", findings), ("Checks", checks), ("Coverage", summary)]
            if data["citations"] is not None:
                sheets.append(("Citations", [FIELDS["citations"].split(",")] + data["citations"]))
            payload = workbook(sheets)
            with open(output, "xb", opener=lambda p, f: os.open(p, f, 0o600)) as stream:
                stream.write(payload)
        for row in summary[1:]:
            print(" | ".join(row), file=sys.stderr)
    except ImportError:
        p.error("Install openpyxl for Excel output or choose .csv")
    except (OSError, ValueError, csv.Error) as err:
        p.error(str(err))


if __name__ == "__main__":
    main()
