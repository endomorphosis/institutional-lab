"""Exact row-wise late-payment ratio bounds from the IRS TY2022 projection map."""

import argparse
import json
import re
import subprocess
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
TYPES = ("all_taxes", "individual_income", "corporation_income", "employment", "estate")


def sources():
    return json.loads((HERE / "sources.json").read_text())


def validate_pdf(path, src):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != src["raw_pdf"]["sha256"]:
        raise ValueError("not the pinned IRS Publication 5870 PDF")
    text = subprocess.check_output(["pdftotext", "-layout", "-", "-"], input=raw).decode()
    if "Tax Gap Projections for Tax Year 2022" not in text or "By Type of Tax" not in text:
        raise ValueError("source map anchors absent")
    for key, row in src["rows"].items():
        leader = r"^\s*\$" + re.escape(row[0]) + r"[ \t]+\$" + re.escape(row[1]) + r"\s"
        matches = [x for x in text.splitlines() if re.match(leader, x)]
        if len(matches) != 1:
            raise ValueError(f"missing or ambiguous IRS display row: {key}")
        observed = [number or marker for number, marker in re.findall(r"\$([\d,]+(?:\.\d+)?)|(#)", matches[0])]
        if observed != row:
            raise ValueError(f"raw map disagrees with {key} transcription")


def _rounding_interval(value):
    if not re.fullmatch(r"(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?", value):
        raise ValueError("expected a nonnegative displayed number")
    point = Fraction(value.replace(",", ""))
    half = Fraction(1, 2 * 10 ** len(value.partition(".")[2]))
    return max(0, point - half), point + half


def _row_bounds(gross, late, net):
    g0, g1 = _rounding_interval(gross)
    l0, l1 = _rounding_interval(late)
    n0, n1 = _rounding_interval(net)
    if g0 <= 0:
        raise ValueError("positive gross required for ratio")
    lower_late = max(l0, g0 - n1)
    upper_late = min(l1, g1 - n0)
    low = (lower_late, min(n1, g1 - lower_late))
    high = (upper_late, max(n0, g0 - upper_late))
    if not all(g0 <= l + n <= g1 and l0 <= l <= l1 and n0 <= n <= n1 for l, n in (low, high)):
        raise ValueError("published margins cannot reconcile under assumed rounding")

    def witness(pair):
        l, n = pair
        return {"gross": str(l + n), "combined_late": str(l), "net": str(n), "share": str(l / (l + n))}

    display = tuple(Fraction(v.replace(",", "")) for v in (gross, late, net))
    naive = display[1] / display[0]
    return {
        "lower_witness": witness(low),
        "upper_witness": witness(high),
        "unreconciled_display_share": str(naive),
        "unreconciled_display_share_in_bounds": low[0] / sum(low) <= naive <= high[0] / sum(high),
        "display_identity_residual_billion": str(display[0] - display[1] - display[2]),
    }


def assess(src):
    if set(TYPES) != set(src["rows"]) or len(set(src["columns"])) != len(src["columns"]):
        raise ValueError("unexpected display rows or columns")
    bounds = {}
    for name in TYPES:
        row = dict(zip(src["columns"], src["rows"][name], strict=True))
        bounds[name] = _row_bounds(row["gross"], row["combined_late"], row["net"])
    def share(name, which):
        return Fraction(bounds[name][which + "_witness"]["share"])

    order = sorted(TYPES, key=lambda name: share(name, "lower"), reverse=True)
    separated = all(share(a, "lower") > share(b, "upper") for a, b in combinations(order, 2))
    uniform = max(share(name, "lower") for name in TYPES[1:]) <= min(share(name, "upper") for name in TYPES[1:])
    return {
        "schema": "institutional-lab/irs-tax-gap-rounding/v1",
        "raw_pdf_sha256": src["raw_pdf"]["sha256"],
        "scope": "separate row envelopes; no joint cross-type reconciliation constraint",
        "by_tax_row": bounds,
        "strict_row_order_if_separated": order if separated else None,
        "common_rate_compatible_with_all_four_tax_types": uniform,
    }


def pretty(obj):
    return json.dumps(obj, indent=2, sort_keys=True) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="pinned IRS Publication 5870 PDF")
    args = parser.parse_args()
    src = sources()
    validate_pdf(args.pdf, src)
    print(pretty(assess(src)), end="")


if __name__ == "__main__":
    main()
