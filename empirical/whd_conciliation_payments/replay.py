"""Reconcile the DOL OIG FY2020 conciliation counts and bound unobserved receipts."""

import argparse
import json
import re
import subprocess
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = ("cases", "conciliations", "published_percent", "assessed_wage_dollars", "reported_affected")


def sources():
    return json.loads((HERE / "sources.json").read_text())


def validate_pdf(path, src):
    pin = src["raw_pdf"]
    raw = path.read_bytes()
    if len(raw) != pin["bytes"] or sha256(raw).hexdigest() != pin["sha256"]:
        raise ValueError("not the pinned DOL OIG PDF")
    p = str(src["physical_page"])
    txt = subprocess.check_output(
        ["pdftotext", "-layout", "-f", p, "-l", p, "-", "-"], input=raw
    ).decode("utf-8")
    if "Table 1:" not in txt or "Table 2:" not in txt:
        raise ValueError("source table anchors absent")
    one, two = txt.split("Table 2:", 1)

    def line(text, label):
        found, = re.findall(r"^\s*" + re.escape(label) + r"[ \t]+([^\n]+)$", text, re.M)
        return tuple(int(s.replace(",", "")) for s in re.findall(r"\d[\d,]*", found))

    percent_line, = re.findall(r"^[ \t]*Percent using[ \t]*\n([^\n]+)$", one, re.M)
    table1 = [line(one, label)[-1] for label in ("Total Cases", "Conciliations")]
    table1.append(int(re.findall(r"(\d+)%", percent_line)[-1]))
    if table1 != src["non_ffcra_2020_table1"]:
        raise ValueError("FY2020 non-FFCRA counting rows differ")
    for row in src["table2"]:
        if line(two, row["act"]) != tuple(row[k] for k in FIELDS):
            raise ValueError(f"raw table disagrees with {row['act']} transcription")


def evaluate(src):
    rows = src["table2"]
    if [r["act"] for r in rows] != ["FFCRA", "FLSA", "All Other Acts"]:
        raise ValueError("unexpected act order or missing group")
    scores = []
    for row in rows:
        n, c, percent, dollars, affected = (row[name] for name in FIELDS)
        if not all(type(x) is int and x > 0 for x in (n, c, percent, dollars, affected)) or c > n:
            raise ValueError("invalid table counts")
        exact = Fraction(c, n)
        if int(100 * exact + Fraction(1, 2)) != percent:
            raise ValueError("case share does not round to the published percentage")
        scores.append({
            **row,
            "case_share": str(exact),
            "assessed_dollars_per_conciliation": str(Fraction(dollars, c)),
            "assessed_dollars_per_reported_affected": str(Fraction(dollars, affected)),
        })

    count = sum(r["cases"] for r in rows[1:])
    conciliated = sum(r["conciliations"] for r in rows[1:])
    share = Fraction(conciliated, count)
    if [count, conciliated, int(100 * share + Fraction(1, 2))] != src["non_ffcra_2020_table1"]:
        raise ValueError("non-FFCRA rows do not reconcile to Table 1")
    a, b = (Fraction(r["assessed_dollars_per_reported_affected"]) for r in scores[:2])
    return {
        "schema": "institutional-lab/whd-conciliation-payment-bounds/v1",
        "pinned_report_sha256": src["raw_pdf"]["sha256"],
        "table2": scores,
        "table1_non_ffcra_reconciled": True,
        "non_ffcra_case_share": str(share),
        "pooled_as_printed_case_share": str(Fraction(sum(r["conciliations"] for r in rows),
                                                    sum(r["cases"] for r in rows))),
        "ffcra_minus_flsa": {
            "assessed_dollars_per_reported_affected": str(a - b),
            "cash_break_even_ffcra_paid_share_over_positive_flsa_paid_share": str(b / a),
            "cash_gap_lower_and_upper_if_separate_dollar_shares_in_unit_interval": [str(-b), str(a)],
            "cash_gap_at_ffcra_half_and_flsa_full": str(a / 2 - b),
            "cash_gap_at_both_full": str(a - b),
        },
    }


def pretty(data):
    return json.dumps(data, indent=2, sort_keys=True) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="pinned raw OIG report PDF")
    args = parser.parse_args()
    src = sources()
    validate_pdf(args.pdf, src)
    print(pretty(evaluate(src)), end="")


if __name__ == "__main__":
    main()
