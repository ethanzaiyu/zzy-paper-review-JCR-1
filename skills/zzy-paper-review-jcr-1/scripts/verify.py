"""Check short manuscript quotations against a specific local source version."""
import argparse
import csv
import json
import os
import re
from collections import Counter
from pathlib import Path

import locate

COLUMNS = ["id", "sha256", "locator", "quote"]


def normalized(text):
    # Preserve case, signs, decimals and punctuation; collapse only whitespace.
    return " ".join(text.split())


def split_number(text, quote):
    start = text.find(quote)
    before = text[:start].rstrip()
    after = text[start + len(quote):]
    if quote[0].isdigit() and (re.search(r"[+−-]$", before) or
                               re.search(r"\d[.,]?$", text[:start])):
        return True
    return quote[-1].isdigit() and bool(re.match(r"[.,]?\d", after))


def check(source, anchors):
    texts = {}
    for row in source["records"]:
        key = row["locator"]
        if key in texts:
            raise ValueError("Ambiguous document locator")
        texts[key] = normalized(row["text"])
    seen = set()
    results = []
    for line, fields in enumerate(anchors, 2):
        if len(fields) != 4:
            raise ValueError(f"Expected four fields in record {line}")
        ident, digest, locator, quote = map(str.strip, fields)
        quote = normalized(quote)
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", ident):
            raise ValueError(f"Use short stable IDs in record {line}")
        if not re.fullmatch(r"[0-9a-fA-F]{64}", digest):
            raise ValueError(f"Invalid SHA-256 in record {line}")
        key = (ident, digest.lower(), locator, quote)
        if not locator or not quote:
            state = "empty"
        elif digest.lower() != source["sha256"]:
            state = "version_changed"
        elif locator not in texts:
            state = "unknown_locator"
        elif key in seen:
            state = "duplicate_row"
        elif quote not in texts[locator]:
            state = "quote_missing"
        elif len(quote) < 4:
            state = "short_quote"
        elif texts[locator].find(quote) != texts[locator].rfind(quote):
            state = "ambiguous_quote"
        elif split_number(texts[locator], quote) or "\ufffc" in quote:
            state = "check_context"
        else:
            state = "found"
        results.append(dict(id=ident, record=line, locator=locator, state=state))
        seen.add(key)
    if not results:
        raise ValueError("No anchor rows")
    return {"sha256": source["sha256"], "warnings": source["warnings"],
            "limitations": source["limitations"] + [
                "A match is a substring in extracted text. Check context, numbers, "
                "omitted material and scientific support against the rendered source."],
            "counts": dict(Counter(row["state"] for row in results)), "anchors": results}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("anchors", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    if args.output.suffix.lower() != ".json" or args.output.exists() or args.output.is_symlink():
        p.error("Choose a new .json output file")
    if not args.anchors.is_file() or args.anchors.stat().st_size > 4 * 1024**2:
        p.error("Expected an anchor CSV up to 4 MiB")
    try:
        with args.anchors.open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.reader(stream, strict=True)
            if next(rows, None) != COLUMNS:
                raise ValueError("Expected id,sha256,locator,quote")
            result = check(locate.index(args.source), rows)
        with open(args.output, "x", encoding="utf-8", opener=lambda name, flags: os.open(name, flags, 0o600)) as out:
            json.dump(result, out, ensure_ascii=False, indent=2)
            out.write("\n")
    except (ValueError, OSError, csv.Error) as exc:
        p.error(str(exc))
    except Exception as exc:
        p.error(f"Could not process document ({type(exc).__name__})")
    print(json.dumps(result["counts"]))
    if set(result["counts"]) != {"found"}:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
