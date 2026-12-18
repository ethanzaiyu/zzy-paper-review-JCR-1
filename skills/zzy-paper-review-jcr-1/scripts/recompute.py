"""Recompute descriptive metrics from reviewed, long-form CSV. Offline, Python 3.9+."""
import argparse
import csv
import hashlib
import io
import json
import re
from decimal import Decimal, DecimalException, localcontext
from pathlib import Path

HEADER = "result,location,metric,input_unit,unit,reported,tolerance,n,record,x,y"
FORMULA = {
    "mean": "sum(x)/n",
    "sample_sd": "sqrt((n*sum(x^2)-sum(x)^2)/(n*(n-1)))",
    "mae": "sum(abs(y-x))/n",
    "rmse": "sqrt(sum((y-x)^2)/n)",
    "accuracy_pct": "100*sum(x==y)/n",
    "proportion": "x/y (successes / total)",
    "pp_change": "100*(y-x), input fractions",
    "relative_pct": "100*(y-x)/x, positive baseline",
}
UNITS = {"accuracy_pct": ("class", "%"), "proportion": ("count", "fraction"),
         "pp_change": ("fraction", "pp"), "relative_pct": (None, "%")}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(raw):
    require(len(raw) <= 48 and re.fullmatch(
        r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]{1,3})?", raw),
        "expected finite decimal")
    d = Decimal(raw)
    require(len(d.as_tuple().digits) <= 20 and abs(d.adjusted()) <= 50,
            "expected <=20 digits, adjusted exponent in [-50,50]")
    return d


def load(data):
    rows = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    require(next(rows, None) == HEADER.split(","), "expected header: " + HEADER)
    groups = {}
    for row in rows:
        line = f"line {rows.line_num}: "
        require(len(row) == 11, line + "expected eleven columns")
        require(all(s == s.strip() and s.isprintable() for s in row) and all(row[:-1]),
                line + "missing, untrimmed or non-printable field")
        rid, loc, metric, src, unit, reported, tol, n, record, x, y = row
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", rid), line + "invalid result ID")
        require(metric in FORMULA, line + "unknown metric")
        require(re.fullmatch(r"[1-9][0-9]{0,8}", n), line + "invalid expected n")
        src_expected, out = UNITS.get(metric, (src, src))
        require((src_expected is None or src == src_expected) and unit == out,
                line + "inconsistent units")
        require(bool(y) == (metric not in ("mean", "sample_sd")), line + "check y column")
        meta, values = groups.setdefault(rid, (row[1:8], {}))
        require(row[1:8] == meta, line + "inconsistent group fields")
        require(record not in values, line + "duplicate record in result")
        if metric == "accuracy_pct":
            require(all(re.fullmatch(r"0|[1-9][0-9]*", v) for v in (x, y)),
                    line + "use nonnegative integer class codes without leading zeros")
        else:
            try:
                x, y = number(x), number(y) if y else None
            except ValueError as exc:
                raise ValueError(line + str(exc)) from exc
        values[record] = (x, y, rows.line_num)
    require(groups, "empty input")
    return groups


def calculate(metric, pairs):
    xs = [x for x, _, _ in pairs]
    n = len(xs)
    hundred = Decimal(100)
    if metric == "mean":
        return sum(xs) / n
    if metric == "sample_sd":
        require(n > 1, "sample_sd requires two or more observations")
        return ((n * sum(x*x for x in xs) - sum(xs)**2) / (n*(n-1))).sqrt()
    if metric == "mae":
        return sum(abs(y-x) for x, y, _ in pairs) / n
    if metric == "rmse":
        return (sum((y-x)**2 for x, y, _ in pairs) / n).sqrt()
    if metric == "accuracy_pct":
        return hundred * sum(x == y for x, y, _ in pairs) / n
    require(n == 1, "this metric requires exactly one input pair")
    x, y, _ = pairs[0]
    if metric == "proportion":
        require(x % 1 == y % 1 == 0 and y > 0 and 0 <= x <= y,
                "invalid counts or denominator")
        return x / y
    if metric == "pp_change":
        require(0 <= x <= 1 and 0 <= y <= 1, "expected fractions within [0,1]")
        return hundred * (y-x)
    require(x > 0, "relative_pct requires a positive baseline")
    return hundred * (y-x) / x


def summarize(rid, meta, records):
    loc, metric, src, unit, reported, tol, n = meta
    require(len(records) == int(n), "observation count differs from n")
    reported, tol = number(reported), number(tol)
    require(tol >= 0, "negative tolerance")
    pairs = list(records.values())
    with localcontext() as ctx:
        # Input bounds keep the squared sums exact before division.
        ctx.prec = 280
        value = calculate(metric, pairs)
        ctx.prec = 40
        computed = +value
        ctx.prec = 280
        require((abs(reported-computed) <= tol) == (abs(reported-value) <= tol),
                "rounding changes tolerance decision, inspect manually")
        delta = abs(reported-computed)
    warnings = []
    for index, axis in enumerate("xy"):
        if len(pairs) > 1 and pairs[0][index] is not None and len({p[index] for p in pairs}) == 1:
            warnings.append("constant " + axis)
    return dict(result=rid, location=loc, metric=metric, formula=FORMULA[metric],
                input_unit=src, unit=unit, reported=str(reported), computed=str(computed),
                tolerance=str(tol), absolute_difference=str(delta), within_tolerance=delta <= tol,
                n=len(pairs), source_lines=[p[2] for p in pairs], warnings=warnings)


def run(source, out):
    data = source.read_bytes()
    results = []
    for rid, (meta, records) in load(data).items():
        try:
            results.append(summarize(rid, meta, records))
        except ValueError as exc:
            raise ValueError(f"{rid}: {exc}") from exc
    out.mkdir(mode=0o700, exist_ok=False)
    log = {"input_sha256": hashlib.sha256(data).hexdigest(), "computed_precision": 40,
           "results": results}
    with (out / "calculations.json").open("x", encoding="utf-8") as file:
        json.dump(log, file, ensure_ascii=False, indent=2)
    with (out / "numbers.csv").open("x", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(("location", "reported", "computed", "tolerance"))
        for r in results:
            writer.writerow([f"{r['result']} | {r['location']} [{r['unit']}]",
                             r["reported"], r["computed"], r["tolerance"]])
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        results = run(args.source, args.output)
    except (ValueError, OSError, csv.Error, DecimalException) as exc:
        parser.error(str(exc))
    print(f"{len(results)} results, {sum(not r['within_tolerance'] for r in results)} discrepancies, "
          f"{sum(bool(r['warnings']) for r in results)} results with warnings")
