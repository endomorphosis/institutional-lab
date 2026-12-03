"""Replay Table ES.1 from the pinned MDRC executive-summary PDF (local inputs only)."""

import argparse
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


SOURCE_SHA256 = "42b097f3a9e617623560cef03f77503464f6725275603823f649f6b2769aa73d"
SOURCE_URL = "https://www.mdrc.org/sites/default/files/PJAC_Impact_Report_Exec_Sum_2023.pdf"
TABLE_HEADER = "TABLE ES.1 Effects on Child Support Payments and Debt and Civil Contempt Filings"
COL_GROUPS = ("Confirmatory outcomes", "Secondary outcomes")
OUTCOMES = (
    ("confirmatory", "payment_to_obligation_ratio", "Proportion of monthly child support obligation paida (%)", "%"),
    ("confirmatory", "open_case_months_with_any_payment", "Proportion of months with any payment (%)", "%"),
    ("confirmatory", "civil_contempt_filing", "Civil contempt of court filed (%)", "%"),
    ("secondary", "any_payment", "Any payment made (%)", "%"),
    ("secondary", "total_amount_paid", "Total amount paid ($)", "$"),
    ("secondary", "debt_final_month", "Total debt amount in the final month of the follow-up period ($)", "$"),
)
SITES = ("Arizona", "California", "Franklin County", "Michigan", "Stark County", "Virginia")
UINT = r"(?:0|[1-9][0-9]{0,2}(?:,[0-9]{3})*)"
NUMBER = rf"-?{UINT}(?:\.[0-9]+)?"
ROW = re.compile(
    rf"(?P<label>.+?)\s{{2,}}(?P<pjac>{NUMBER})\s{{2,}}(?P<bau>{NUMBER})\s{{2,}}"
    rf"(?P<effect>{NUMBER})\s*(?P<mark>\*{{0,3}})\s{{2,}}"
    rf"\((?P<lower>{NUMBER}),\s+(?P<upper>{NUMBER})\)\Z"
)


def _check(condition, error):
    if not condition:
        raise ValueError(error)


def _single(pattern, text, label):
    matches = list(re.finditer(pattern, text))
    _check(len(matches) == 1, f"expected exactly one {label}")
    return matches[0]


def _integer(text):
    _check(re.fullmatch(UINT, text) is not None, "invalid printed sample count")
    return int(text.replace(",", ""))


def _decimal(text, units, *, level=False):
    value = Decimal(text.replace(",", ""))
    exponent = -1 if units == "%" else 0
    _check(value.as_tuple().exponent == exponent, "wrong table amount precision for units")
    if level:
        _check(value >= 0 and (units == "$" or value <= 100), "invalid displayed group level")
    return value


def _direction(low, high):
    return "entirely_negative" if high < 0 else "entirely_positive" if low > 0 else "contains_zero"


def _row(bucket, key, units, printed):
    a = _decimal(printed["pjac"], units, level=True)
    b = _decimal(printed["bau"], units, level=True)
    estimate, low, high = (_decimal(printed[field], units) for field in ("effect", "lower", "upper"))
    _check(low <= estimate <= high, f"printed effect outside ordered confidence interval: {key}")
    subtraction = a-b
    discrepancy = subtraction-estimate
    rounding_unit = Decimal("0.1") if units == "%" else Decimal(1)
    _check(abs(discrepancy) <= rounding_unit, f"display difference beyond one last-place unit: {key}")
    return {
        "outcome": key, "outcome_family": bucket,
        "group_level_unit": "percent" if units == "%" else "USD",
        "effect_and_interval_unit": "percentage_points" if units == "%" else "USD",
        "pjac_level_displayed": str(a), "business_as_usual_level_displayed": str(b),
        "effect_printed": str(estimate), "confidence_interval_90_percent_printed": [str(low), str(high)],
        "significance_mark_printed": printed["mark"],
        "subtraction_of_displayed_levels": str(subtraction),
        "subtraction_minus_effect_printed": str(discrepancy),
        "displayed_subtraction_matches_printed_effect": discrepancy == 0,
        "componentwise_interval_position": _direction(low, high),
    }


def _norm(text):
    return " ".join(text.split())


def parse_layout(text):
    """Parse and validate the printed table, notes, and adjacent definition passages."""
    pages = [page for page in text.split("\f") if page.strip()]
    _check(len(pages) == 3, "expected executive-summary PDF pages 12–14")
    preceding, table, following = pages
    _check(TABLE_HEADER in table and TABLE_HEADER not in preceding and TABLE_HEADER not in following
           and "Testing a New Approach to Addressing Nonpayment of Child Support | 5" in table,
           "unexpected table placement or printed page")
    sample_row = _single(
        rf"(?m)^ *Sample size \(total = ({UINT})\) {{2,}}({UINT}) {{2,}}({UINT}) *$",
        table, "sample-size row"
    )
    total, pjac, bau = map(_integer, sample_row.groups())
    _check(pjac + bau == total, "assignment groups do not sum to table sample")
    before = table[:sample_row.start()]
    start = before.index(TABLE_HEADER)
    block = [line.strip() for line in before[start:].splitlines() if line.strip()]
    _check(tuple(line for line in block if line in COL_GROUPS) == COL_GROUPS,
           "missing or reordered outcome families")
    header_part = _norm(" ".join(block[:block.index(COL_GROUPS[0])]))
    _check(all(label in header_part for label in (
        "After One Year", "90 Percent", "Confidence", "PJAC Services",
        "Business-as-", "Usual Group", "Difference", "Interval",
    )), "unexpected comparative table header")
    rows = []
    for family, name in zip(COL_GROUPS, ("confirmatory", "secondary")):
        family_begin = block.index(family) + 1
        family_end = block.index(COL_GROUPS[1]) if name == "confirmatory" else len(block)
        parsed = []
        for line in block[family_begin:family_end]:
            match = ROW.fullmatch(line)
            if match:
                parsed.append(match.groupdict())
            else:
                _check(bool(parsed), "unexpected line before outcome")
                parsed[-1]["label"] += " " + line
        expected = [spec for spec in OUTCOMES if spec[0] == name]
        _check([p["label"] for p in parsed] == [label for _, _, label, _ in expected],
               f"missing, reordered or malformed {name} outcome rows")
        rows.extend(_row(bucket, key, units, p) for (bucket, key, _, units), p in zip(expected, parsed))

    notes = _norm(table[sample_row.end():])
    _check("regression-adjusted, controlling for pre–random assignment characteristics" in notes
           and "Rounding may cause slight discrepancies" in notes
           and "Statistical significance levels are indicated as: *** = 1 percent; ** = 5 percent; * = 10 percent" in notes,
           "missing table adjustment, rounding or significance notes")
    cohort = _single(
        r"sample includes noncustodial parents enrolled from ([A-Z][a-z]+ [0-9]+, 20[0-9]{2}), through ([A-Z][a-z]+ [0-9]+, 20[0-9]{2})\.",
        notes, "early-cohort date note"
    )
    site_block = _single(r"Sample sizes by site are: (.*?)\.", notes, "site counts")[1]
    site_counts = re.findall(rf"([A-Za-z ]+?) = ({UINT})(?=;|$)", site_block)
    sites = {name.strip(): _integer(value) for name, value in site_counts}
    _check(tuple(name.strip() for name, _ in site_counts) == SITES and sum(sites.values()) == total,
           "site counts or reconciliation mismatch")
    az = _single(r"median order on debt was \$([0-9]+), so \$([0-9]+) was added", notes, "Arizona obligation proxy")
    va = _single(r"minimum order on debt is \$([0-9]+).*?\$([0-9]+) was added", notes, "Virginia obligation proxy")
    _check(az[1] == az[2] and va[1] == va[2] and "obligation amounts from adjacent months" in notes
           and "information provided at study enrollment" in notes, "inconsistent proxy/imputation note")
    _check("sum of all payments a parent made across cases over the one-year follow-up period" in _norm(preceding)
           and "total amount the parent was ordered to pay across cases during that same period" in notes,
           "missing annual parent-level payment/obligation definition")
    _check("had an open case and any payment was made, divided by the number of months" in _norm(following)
           and "that parent had an open case" in _norm(following), "missing open-case months denominator")
    return {
        "cohort": {
            "total": total, "pjac_assignment": pjac, "business_as_usual_assignment": bau,
            "site_counts": sites, "enrolled_from_printed": cohort[1], "enrolled_through_printed": cohort[2],
            "follow_up_years": 1, "scope": "Table ES.1 early enrolled cohort, not total demonstration enrollment.",
        },
        "measurement": {
            "payment_to_obligation_ratio": "Each parent’s payments across cases over one year divided by that "
                                           "parent’s orders across cases over the same year. Not a ratio of "
                                           "group totals or mean of that parent’s monthly ratios.",
            "open_case_months_with_any_payment": "Months with an open case and any payment divided by months "
                                                "with an open case in the one-year follow-up.",
            "debt_order_proxies_usd": {"Arizona": int(az[1]), "Virginia": int(va[1])},
            "california_missing_obligation_fill": "Study-enrollment information and amounts from adjacent months.",
            "data_type": "Child support administrative records; table uses regression-adjusted group levels and differences.",
        },
        "outcomes": rows,
        "printed_significance_mark_legend": {"***": "1 percent", "**": "5 percent", "*": "10 percent"},
        "componentwise_90_percent_sign_diagnostic": {
            sign: [row["outcome"] for row in rows if row["componentwise_interval_position"] == sign]
            for sign in ("entirely_negative", "contains_zero", "entirely_positive")
        },
    }


def evaluate(path):
    raw = Path(path).read_bytes()
    _check(sha256(raw).hexdigest() == SOURCE_SHA256, "pinned MDRC PDF SHA256 mismatch")
    rendered = subprocess.run(
        ["pdftotext", "-f", "12", "-l", "14", "-layout", "-enc", "UTF-8", "-", "-"],
        input=raw, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
    )
    return {
        "schema": "mdrc-pjac-assignment-contrast-es1/v1",
        "source": {"url": SOURCE_URL, "sha256": SOURCE_SHA256, "bytes": len(raw),
                   "author": "Melanie Skemer", "publisher": "MDRC", "published": "2023-04",
                   "pdf_pages_read": [12, 13, 14], "table_pdf_page": 13, "printed_page": 5, "table": "ES.1"},
        "scope": [
            "Publisher-reported randomized assignment contrast: offer of the bundled PJAC approach "
            "versus business-as-usual enforcement, not PJAC participation or actual contempt receipt.",
            "The printed effects and individual 90% intervals are preserved. Differences computed from rounded "
            "group displays are shown separately and do not replace the publisher's estimates.",
            "Interval position relative to zero is componentwise, not simultaneous coverage or a joint test. "
            "An interval containing zero does not establish equivalence or an exact zero.",
            "The randomized comparison does not separately identify contempt's effect, mediation by service "
            "components, capacity or motivation in individuals, or effects in other populations.",
        ],
        **parse_layout(rendered.stdout.decode("utf-8")),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = json.dumps(evaluate(args.pdf), indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if args.output is None:
        print(data, end="")
    else:
        _check(not (args.output.resolve() == args.pdf.resolve()
                    or (args.output.exists() and args.output.samefile(args.pdf))),
               "output must not overwrite source")
        args.output.write_text(data, encoding="utf-8")


if __name__ == "__main__":
    main()
