"""Parse the four pinned OCSS PDF tables locally and compare descriptive orderings."""

import argparse
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import subprocess


SOURCE_SHA256 = "3fba1902b7eba48970720eea8d58b03d351256b2a16a7e3afcaa44b182198a59"
SOURCE_URL = "https://acf.gov/sites/default/files/documents/ocse/fy_2024_preliminary_report.pdf"
YEARS = (2020, 2021, 2022, 2023, 2024)
TABLES = (
    (85, 91, 26, "arrears_unpaid_fiscal_year_end_dollars"),
    (86, 92, 27, "support_distributed_as_arrears_during_fiscal_year_dollars"),
    (87, 93, 28, "cases_with_arrears_during_fiscal_year"),
    (88, 94, 29, "cases_with_qualifying_payment_during_fiscal_year"),
)
JURISDICTIONS = frozenset(
    "ALABAMA|ALASKA|ARIZONA|ARKANSAS|CALIFORNIA|COLORADO|CONNECTICUT|DELAWARE|DIST. OF COL.|"
    "FLORIDA|GEORGIA|GUAM|HAWAII|IDAHO|ILLINOIS|INDIANA|IOWA|KANSAS|KENTUCKY|LOUISIANA|MAINE|"
    "MARYLAND|MASSACHUSETTS|MICHIGAN|MINNESOTA|MISSISSIPPI|MISSOURI|MONTANA|NEBRASKA|NEVADA|"
    "NEW HAMPSHIRE|NEW JERSEY|NEW MEXICO|NEW YORK|NORTH CAROLINA|NORTH DAKOTA|OHIO|OKLAHOMA|"
    "OREGON|PENNSYLVANIA|PUERTO RICO|RHODE ISLAND|SOUTH CAROLINA|SOUTH DAKOTA|TENNESSEE|TEXAS|UTAH|"
    "VERMONT|VIRGIN ISLANDS|VIRGINIA|WASHINGTON|WEST VIRGINIA|WISCONSIN|WYOMING".split("|")
)
TOTAL = "TOTALS"
PR_NOTE = "¹ Puerto Rico data were unreliable for OCSE-157, line 28 for FY 2022."
NO_QA_NOTE = "FY 2023 and FY 2024 data reliability information not available at the time of publication."
CELL = re.compile(r"\$?(?:0|[1-9][0-9]{0,2}(?:,[0-9]{3})*)\Z")


def _check(condition, message):
    if not condition:
        raise ValueError(message)


def parse_layout(text):
    """Require fixed release markers; preserve the published Puerto Rico FY22 cell and its flag."""
    pages = [page for page in text.split("\f") if page.strip()]
    _check(len(pages) == len(TABLES), "expected four pdftotext pages")
    data = {}
    for page, (table, printed_page, line, field) in zip(pages, TABLES):
        rendered = [s.strip() for s in page.splitlines() if s.strip()]
        banner = [index for index, s in enumerate(rendered) if s.startswith(f"Table P-{table} ")]
        _check(len(banner) == 1 and str(printed_page) in rendered, f"missing table/page marker for P-{table}")
        year_line = banner[0] + 1
        _check(year_line < len(rendered)
               and rendered[year_line].split() == ["STATES", *map(str, YEARS)], f"invalid fiscal-year header P-{table}")
        citation = f"Source: Form OCSE-157, line {line}."
        _check(rendered.count(citation) == 1 and rendered.index(citation) > year_line, f"bad source line P-{table}")
        citation_index = rendered.index(citation)
        notes = rendered[citation_index+1:]
        _check((PR_NOTE in notes) == (line == 28) and (NO_QA_NOTE in notes) == (line in (28, 29)),
               f"missing or unexpected reliability note for P-{table}")
        records = {}
        for row in rendered[year_line+1:citation_index]:
            tokens = re.split(r"\s{2,}", row)
            _check(len(tokens) == 6 and all(CELL.fullmatch(value) for value in tokens[1:]),
                   f"invalid data row in P-{table}")
            label, *values = tokens
            if line == 28 and label == "PUERTO RICO ¹":
                label = "PUERTO RICO"
            elif line == 28 and label == "PUERTO RICO":
                raise ValueError("missing Puerto Rico reliability marker")
            _check(label in JURISDICTIONS | {TOTAL} and label not in records,
                   f"unexpected or duplicate jurisdiction in P-{table}: {label}")
            _check(line < 28 or not any(value.startswith("$") for value in values),
                   f"unexpected currency units in P-{table}")
            records[label] = tuple(int(v.replace("$", "").replace(",", "")) for v in values)
        _check(set(records) == JURISDICTIONS | {TOTAL}, f"incomplete jurisdiction set for P-{table}")
        _check(tuple(sum(records[label][j] for label in JURISDICTIONS) for j in range(len(YEARS))) == records[TOTAL],
               f"jurisdiction sum differs from printed national totals in P-{table}")
        data[field] = records
    return data


def measure(stock, flow, with_arrears, with_payment):
    """Two ratios with different units, time bases and denominators."""
    _check(all(type(x) is int and x >= 0 for x in (stock, flow, with_arrears, with_payment))
           and stock != 0 and with_arrears != 0 and with_payment <= with_arrears,
           "invalid counts, stocks, flows or undefined denominators")
    return Fraction(with_payment, with_arrears), Fraction(flow, stock)


def opposite_orderings(profiles):
    counts = {"all_pairs": 0, "strict_opposite": 0, "same_direction": 0, "tie_in_either": 0}
    for (a, b), (c, d) in combinations(profiles, 2):
        result = (a-c) * (b-d)
        counts["all_pairs"] += 1
        counts["strict_opposite" if result < 0 else "same_direction" if result > 0 else "tie_in_either"] += 1
    return counts


def _sign(x):
    return "increase" if x > 0 else "decrease" if x < 0 else "unchanged"


def _percent(r):
    with localcontext() as ctx:
        ctx.prec = 50
        return f"{Decimal(100 * r.numerator) / Decimal(r.denominator):.8f}"


def analyze(data):
    cols = [field for _, _, _, field in TABLES]
    labels = sorted(JURISDICTIONS | {TOTAL})
    by_label = {}
    for label in labels:
        pair_series = [measure(*(data[field][label][j] for field in cols)) for j in range(len(YEARS))]
        by_label[label] = pair_series

    annual = {}
    for j, year in enumerate(YEARS):
        excluded = {"PUERTO RICO"} if year == 2022 else set()
        counts = opposite_orderings(by_label[label][j] for label in sorted(JURISDICTIONS - excluded))
        annual[str(year)] = {"jurisdictions_count": len(JURISDICTIONS - excluded),
                             "flagged_jurisdictions_excluded": sorted(excluded), **counts}
        if excluded:
            annual[str(year)]["published_numeric_sensitivity_including_unreliable_row"] = opposite_orderings(
                by_label[label][j] for label in sorted(JURISDICTIONS)
            )

    endpoint_counts = {}
    endpoint_opp = []
    for label in sorted(JURISDICTIONS):
        (r0, f0), (r1, f1) = by_label[label][0], by_label[label][-1]
        key = _sign(r1-r0) + "_reach__" + _sign(f1-f0) + "_flow_over_stock"
        endpoint_counts[key] = endpoint_counts.get(key, 0) + 1
        if (r1-r0)*(f1-f0) < 0:
            endpoint_opp.append(label)

    return {
        "fiscal_years_in_series_order": list(YEARS),
        "jurisdiction_count": len(JURISDICTIONS),
        "published_series": {
            label: {**{field: list(data[field][label]) for field in cols},
                    "case_payment_reach_fraction": [str(reach) for reach, _ in by_label[label]],
                    "dollar_flow_over_end_stock_fraction": [str(flow) for _, flow in by_label[label]]}
            for label in labels
        },
        "highlight_percent_views": {
            label: {"case_payment_reach_percent_rounded_8dp": [_percent(r) for r, _ in by_label[label]],
                    "dollar_flow_over_end_stock_percent_rounded_8dp": [_percent(f) for _, f in by_label[label]]}
            for label in ("OREGON", "WASHINGTON", TOTAL)
        },
        "annual_jurisdiction_pair_orderings": annual,
        "fiscal_2020_to_2024_jurisdiction_direction_counts": endpoint_counts,
        "fiscal_2020_to_2024_opposite_direction_jurisdictions": endpoint_opp,
    }


def evaluate(pdf_path):
    """Verify exact PDF bytes, then invoke Poppler once on those bytes through stdin."""
    raw = Path(pdf_path).read_bytes()
    _check(sha256(raw).hexdigest() == SOURCE_SHA256, "pinned OCSS PDF SHA256 mismatch")
    result = subprocess.run(
        ["pdftotext", "-f", "91", "-l", "94", "-layout", "-enc", "UTF-8", "-", "-"],
        input=raw, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
    )
    return {
        "schema": "ocss-preliminary-arrears-ordering-benchmark/v1",
        "source": {"url": SOURCE_URL, "sha256": SOURCE_SHA256, "bytes": len(raw),
                   "release": "Office of Child Support Services, Preliminary Report for FY 2024",
                   "pdf_pages": [91, 92, 93, 94], "printed_pages": [91, 92, 93, 94],
                   "tables": {f"P-{table}": {"ocse_157_line": line, "measure": field}
                              for table, _, line, field in TABLES}},
        "printed_totals_reconciled": True,
        "data_quality": {
            "known_unreliable_published_cell": {"jurisdiction": "PUERTO RICO", "fiscal_year": 2022,
                                               "ocse_157_line": 28},
            "notes": ["FY 2023 and FY 2024 line 28 and 29 reliability information was unavailable at publication.",
                      "Puerto Rico's flagged cell remains in the published series and national total; "
                      "FY 2022 pair comparison omits Puerto Rico, with an all-reported-numeric sensitivity."],
        },
        "scope": [
            "FY 2024 preliminary report's FY2020–24 state and territory aggregates; not updated case-level records.",
            "Case payment reach is line 29 over line 28. Numerator is qualifying payment activity toward past-due "
            "support during the fiscal year, with part or all distributed to the family as defined by OCSS, "
            "not amount paid or clearance of arrears. Denominator includes "
            "cases with arrears at any time in the fiscal year, including cases closed during it.",
            "Dollar flow over end stock is line 27 over line 26. Amount distributed during the year is not "
            "matched to the end-year unpaid stock or a fixed opening cohort, so this is not a recovered fraction.",
            "Annual pair comparisons omit the separate national totals row. Opposite orderings or directions "
            "reflect nonexchangeable measures, not a ranking of collection effectiveness, adjudication, "
            "individual motivation, or a causal effect.",
        ],
        **analyze(parse_layout(result.stdout.decode("utf-8"))),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    rendered = json.dumps(evaluate(args.pdf), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        _check(not (args.output.resolve() == args.pdf.resolve()
                    or (args.output.exists() and args.output.samefile(args.pdf))),
               "output must not overwrite source")
        args.output.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()
