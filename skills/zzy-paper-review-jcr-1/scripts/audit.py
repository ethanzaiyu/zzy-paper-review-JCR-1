"""Run transparent checks on author-reviewed CSV inputs. Python 3.9+."""
import argparse
import csv
import json
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

FIELDS = {
    "refs": "id,doi",
    "uses": "location,id",
    "numbers": "location,reported,computed,tolerance",
    "dimensions": "location,left,right",
    "findings": "id,claim,priority,location,evidence,impact,confidence,action,acceptance,status",
}


def read(folder, kind):
    path = folder / (kind + ".csv")
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        if rows.fieldnames != FIELDS[kind].split(","):
            raise ValueError(f"{path}: expected {FIELDS[kind]}")
        data = []
        for row in rows:
            if None in row or None in row.values():
                raise ValueError(f"{path}: malformed row {rows.line_num}")
            data.append([v.strip() for v in row.values()])
        return data


def lookup(doi):
    try:
        with urlopen("https://api.crossref.org/works/" + quote(doi, safe=""), timeout=10) as r:
            record = json.load(r)["message"]
        if record["DOI"].lower() == doi:
            return "metadata only", (record.get("title") or [""])[0]
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError):
        pass
    return "unverified", ""


def audit(folder, online=False):
    results = [["check", "location/id", "status", "detail"]]
    ids, seen, used = set(), set(), set()
    for key, raw in read(folder, "refs"):
        if not key:
            raise ValueError("Empty reference id")
        if key in ids:
            results.append(["reference", key, "duplicate id", ""])
        ids.add(key)
        doi = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", raw.lower())
        if not doi:
            status, detail = "no DOI supplied", ""
        elif not re.fullmatch(r"10\.[0-9]{4,9}/[!-~]+", doi):
            status, detail = "check syntax", raw
        elif doi in seen:
            status, detail = "repeated DOI", doi
        else:
            seen.add(doi)
            status, detail = lookup(doi) if online else ("syntax only", doi)
        results.append(["DOI", key, status, detail])
    for loc, key in read(folder, "uses"):
        used.add(key)
        results.append(["citation", loc, "matched id" if key in ids else "unmatched id", key])
    if (folder / "uses.csv").exists():
        for key in sorted(ids - used):
            results.append(["citation", key, "not in supplied uses", ""])
    for loc, a, b, tol in read(folder, "numbers"):
        try:
            a, b, tol = map(Decimal, [a, b, tol])
            if not all(x.is_finite() for x in (a, b, tol)) or tol < 0:
                raise ValueError
            delta = abs(a - b)
            results.append(["number", loc, "within tolerance" if delta <= tol else "mismatch", str(delta)])
        except (InvalidOperation, ValueError, OverflowError):
            results.append(["number", loc, "invalid input", ""])
    for loc, left, right in read(folder, "dimensions"):
        try:
            a, b = [list(map(int, v.split())) for v in (left, right)]
            if len(a) != 7 or len(b) != 7:
                raise ValueError
            state = "consistent" if a == b else "mismatch"
        except ValueError:
            state = "invalid input"
        results.append(["dimension", loc, state, left + " vs " + right])
    return results


def safe(value):
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--crossref", action="store_true", help="Send listed public DOI identifiers to Crossref")
    args = p.parse_args()
    if not any((args.folder / (k + ".csv")).is_file() for k in FIELDS):
        p.error("No recognized input CSV")
    if args.output.exists():
        p.error("Choose a new output path")
    if args.output.suffix not in (".csv", ".xlsx"):
        p.error("Output must be .csv or .xlsx")
    findings = [FIELDS["findings"].split(",")] + read(args.folder, "findings")
    checks = audit(args.folder, args.crossref)
    if args.output.suffix == ".csv":
        with args.output.open("x", encoding="utf-8-sig", newline="") as stream:
            csv.writer(stream).writerows([safe(v) for v in row] for row in checks)
        return
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    book = Workbook()
    book.remove(book.active)
    for name, rows in [("Findings", findings), ("Checks", checks)]:
        ws = book.create_sheet(name)
        for row in rows:
            ws.append([safe(v) for v in row])
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = min(52, max(16, max(len(c.value)*1.6 for c in col)))
            for c in col:
                c.alignment = Alignment(wrap_text=True, vertical="top")
                if c.row == 1:
                    c.font = Font(bold=True, color="FFFFFF")
                    c.fill = PatternFill("solid", fgColor="17365D")
    with args.output.open("xb") as stream:
        book.save(stream)


if __name__ == "__main__":
    main()
