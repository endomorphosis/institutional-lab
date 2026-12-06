"""Rebuild the public PHA voucher-search lease-up coverage and rate benchmark."""

import argparse
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

SOURCE = {
    "url": "https://furmancenter.org/files/blogs/success-rates-by-pha_2018-2022.xlsx",
    "filename": "nyu-furman-hcv-pha.xlsx",
    "bytes": 236570,
    "sha256": "c244b5a8c30cc1d748b51d87f23fd3927dfed25d063d2a46b4e0205ddb5902db",
}
HEADERS = ("PHA code", "PHA name", "Year", "Number of search events",
           "Success rate (1 year)", "Median search time (days)")
YEARS = tuple(range(2018, 2023))
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
# Exhibit 3, printed as percentage points to one decimal place, not workbook rows.
PAPER_PER_MILLE = dict(zip(YEARS, (657, 655, 657, 580, 573), strict=True))


@dataclass(frozen=True)
class Row:
    # An exact released search count, or None for the published <= 10 band.
    searches: int | None
    per_mille: int | None


def rows_from_workbook(raw):
    if len(raw) != SOURCE["bytes"] or sha256(raw).hexdigest() != SOURCE["sha256"]:
        raise ValueError("expected the exact pinned Furman Center workbook")
    # Only parse known internal sheet records after verifying the exact pin.
    with ZipFile(BytesIO(raw)) as z:
        strings = ET.fromstring(z.read("xl/sharedStrings.xml"))
        shared = ["".join(t.text or "" for t in cell.iter(NS + "t"))
                  for cell in strings.findall(NS + "si")]
        tree = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))

    def cell_value(c, coord):
        if c.get("r") != coord or c.find(NS + "f") is not None:
            raise ValueError("unexpected worksheet cell or formula")
        value = c.findtext(NS + "v")
        if value is None or c.get("t", "n") not in {"s", "n"}:
            raise ValueError("unexpected worksheet value")
        return (shared[int(value)] if c.get("t") == "s" else Decimal(value))

    out = {year: {} for year in YEARS}
    for i, r in enumerate(tree.findall(f"{NS}sheetData/{NS}row"), 1):
        if r.get("r") != str(i) or len(r) not in (4, 6):
            raise ValueError("unexpected worksheet row")
        vals = tuple(cell_value(c, f"{label}{i}") for c, label in zip(r, "ABCDEF"[:len(r)], strict=True))
        if i == 1:
            if vals != HEADERS:
                raise ValueError("unexpected worksheet headings")
            continue
        code, name, year, count = vals[:4]
        if (not isinstance(code, str) or not re.fullmatch(r"[A-Z]{2}[0-9]{3}", code)
                or not isinstance(name, str) or not name or year not in out or code in out[year]):
            raise ValueError("bad or duplicate PHA-year")
        if isinstance(count, Decimal) and count == int(count) and count > 0:
            n = int(count)
        elif count == "<= 10":
            n = None
        else:
            raise ValueError("invalid search-count field")
        p = None
        if len(vals) == 6:
            rate, median = vals[4:]
            # Recover the visible rate on its per-mille grid, ignoring tiny
            # binary spreadsheet serialization residue, not actual precision.
            if not isinstance(rate, Decimal) or not isinstance(median, Decimal):
                raise ValueError("unexpected rate or median field")
            p = int((rate * 1000).to_integral_value())
            if (abs(rate * 1000 - p) > Decimal("1e-10") or not 0 <= p <= 1000
                    or not 0 <= median <= 365 or median != int(median) or n is None):
                raise ValueError("invalid published rate/median or missing count")
        out[int(year)][code] = Row(n, p)
    if not all(out.values()):
        raise ValueError("missing release years")
    return out


def success_counts(row):
    """Closed nearest-per-mille count interval (both half-tie choices allowed)."""
    n, p = row.searches, row.per_mille
    if type(n) is not int or type(p) is not int or not 0 < n or not 0 <= p <= 1000:
        raise ValueError("count bounds require a released count and rate")
    lo = max(0, ((2*p - 1)*n + 1999)//2000)
    hi = min(n, (2*p + 1)*n//2000)
    if lo > hi:
        raise ValueError("no integer success count under the rounding envelope")
    return lo, hi


def annual(data, paper_p):
    seen = [r for r in data.values() if r.per_mille is not None]
    blank = [r for r in data.values() if r.per_mille is None]
    n = sum(r.searches for r in seen)
    hidden_n = sum(r.searches for r in blank if r.searches is not None)
    bands = sum(r.searches is None for r in blank)
    hidden_max = hidden_n + 10*bands
    released = [success_counts(r) for r in seen]
    lo, hi = map(sum, zip(*released, strict=True))
    p_lo, p_hi = Fraction(2*paper_p - 1, 2000), Fraction(2*paper_p + 1, 2000)
    a_lo, a_hi = Fraction(lo, n + hidden_max), Fraction(hi + hidden_max, n + hidden_max)
    return {
        "pha_year_rows": len(data),
        "released_rate_rows": len(seen),
        "released_rate_searches": n,
        "missing_rate_exact_searches": hidden_n,
        "missing_rate_band_rows": bands,
        "missing_rate_searches_upper": hidden_max,
        "rate_rows_success_count_bounds": [lo, hi],
        "released_rate_weighted_point": str(Fraction(sum(r.searches*r.per_mille for r in seen), 1000*n)),
        "workbook_all_rows_rate_bounds": [str(a_lo), str(a_hi)],
        "paper_exhibit_3_per_mille": paper_p,
        "paper_rounding_band_disjoint": p_hi < a_lo or a_hi < p_lo,
    }


def decompose(a, b):
    early = {k: r for k, r in a.items() if r.per_mille is not None}
    late = {k: r for k, r in b.items() if r.per_mille is not None}
    common = set(early) & set(late)
    na, nb = (sum(r.searches for r in t.values()) for t in (early, late))
    ma, mb = (sum(t[k].searches for k in common) for t in (early, late))

    terms = {k: [Fraction(0), Fraction(0), Fraction(0)] for k in
             ("within_common_pha_rate", "common_search_weight_mix", "released_support_offset",
              "total_released_change")}
    for sign, rows, n in ((-1, early, na), (1, late, nb)):
        for code, row in rows.items():
            p = Fraction(row.per_mille, 1000)
            low, high = (Fraction(s, row.searches) for s in success_counts(row))
            wa = Fraction(early[code].searches, ma) if code in common else Fraction(0)
            wb = Fraction(late[code].searches, mb) if code in common else Fraction(0)
            actual = wa if sign < 0 else wb
            represented = sign*Fraction(row.searches, n)
            coefficients = (sign*(wa + wb)/2, (wb - wa)/2,
                            represented - sign*actual, represented)
            if sum(coefficients[:3]) != coefficients[3]:
                raise ArithmeticError("per-rate change decomposition did not reconcile")
            for coeff, vals in zip(coefficients, terms.values(), strict=True):
                vals[0] += coeff*p
                vals[1] += min(coeff*low, coeff*high)
                vals[2] += max(coeff*low, coeff*high)
    return {
        "common_released_rate_phas": len(common),
        "early_only_released_rate_phas": len(early) - len(common),
        "late_only_released_rate_phas": len(late) - len(common),
        "early_common_searches": ma,
        "late_common_searches": mb,
        "components": {key: {"point_at_published_rates": str(vals[0]),
                             "integer_rounding_bounds": list(map(str, vals[1:]))}
                       for key, vals in terms.items()},
    }


def build(raw):
    data = rows_from_workbook(raw)
    by_year = {str(t): annual(data[t], PAPER_PER_MILLE[t]) for t in YEARS}
    a_lo, a_hi = map(Fraction, by_year["2018"]["workbook_all_rows_rate_bounds"])
    b_lo, b_hi = map(Fraction, by_year["2022"]["workbook_all_rows_rate_bounds"])
    return {
        "schema": "institutional-lab/furman-pha-leaseup/v1",
        "workbook": SOURCE,
        "observational_unit": "voucher search events in workbook PHA-years",
        "by_issuance_year": by_year,
        "change_2022_minus_2018": {
            "all_workbook_rows_rate_bounds": [str(b_lo - a_hi), str(b_hi - a_lo)],
            "released_support_decomposition": decompose(data[2018], data[2022]),
        },
    }


def pretty(report):
    return json.dumps(report, indent=2, sort_keys=True) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    args = parser.parse_args()
    print(pretty(build(args.workbook.read_bytes())), end="")


if __name__ == "__main__":
    main()
