"""Two-channel stress of Oregon's static health-financing estimates."""

import argparse
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re
import subprocess

SOURCE = Path(__file__).with_name("sources.json")


def _pct_to_per_mille(value):
    return int(10 * F(value.rstrip("%")))


def _memo_page(text, option):
    def total(label):
        pattern = rf"^\s*{re.escape(label)}\s+[\d,]+\s+[\d,]+\s+([\d,]+)"
        rows = re.findall(pattern, text, re.M)
        if len(rows) != 1:
            raise ValueError("memo total row not unique")
        return int(rows[0].replace(",", ""))

    row = re.findall(r"^\s*top 1%\s+(.*)$", text, re.M | re.I)
    if len(row) != 1 or len(row[0].split()) != 6:
        raise ValueError("memo top 1% row not unique or malformed")
    shares = list(map(_pct_to_per_mille, row[0].split()[1:4]))
    return [option, total("HHCC"), total("EPT"), total("HHCC+EPT"), *shares]


def _report_page(text):
    matches = re.findall(r"^\s*Top 1%\s+(.*)$", text, re.M | re.I)
    if len(matches) != 1:
        raise ValueError("report top 1% row not unique")
    shares = re.findall(r"\d+\.\d%", matches[0])
    if len(shares) != 6:
        raise ValueError("unexpected report share support")
    return list(map(_pct_to_per_mille, shares[1:]))


def verify_pdfs(data, folder):
    def page(receipt, num):
        path = folder / receipt["filename"]
        raw = path.read_bytes()
        if len(raw) != receipt["bytes"] or sha256(raw).hexdigest() != receipt["sha256"]:
            raise ValueError(f"PDF provenance mismatch: {path.name}")
        return subprocess.run(
            ["pdftotext", "-layout", "-f", str(num), "-l", str(num), str(path), "-"],
            check=True, capture_output=True, text=True,
        ).stdout

    m, r = (data["pdfs"][k] for k in ("memo", "report"))
    if ([_memo_page(page(m, n), i) for i, n in enumerate(m["physical_pages"], 1)]
            != data["memo_rows"]):
        raise ValueError("memo extract mismatch")
    for n, label in zip(r["physical_pages"], ("r7_top1_hhcc", "r8_top1_combined"), strict=True):
        if _report_page(page(r, n)) != data[f"report_{label}_per_mille"]:
            raise ValueError(f"{label} extract mismatch")


def _display_interval(value):
    return F(2 * value - 1, 2), F(2 * value + 1, 2)


def _component(total, share):
    return F(total * share, 1000), tuple(
        v * w / 1000 for v, w in zip(_display_interval(total), _display_interval(share), strict=True)
    )


def _subtract(a, b):
    return a[0] - b[1], a[1] - b[0]


def _range_record(values):
    return [str(v) for v in values]


def build(data):
    rows = data["memo_rows"]
    if (data["schema"] != "institutional-lab/oregon-health-finance-static/v1"
            or [row[0] for row in rows] != list(range(1, 6))
            or [row[4] for row in rows] != data["report_r7_top1_hhcc_per_mille"]
            or [row[6] for row in rows] != data["report_r8_top1_combined_per_mille"]):
        raise ValueError("unexpected memo/report support or shares")
    output, amounts = [], {}
    for option, hh, payroll, combined, sh, sp, total_share in rows:
        if hh <= 0 or payroll <= 0 or hh + payroll != combined or not all(
            0 < s < 1000 for s in (sh, sp, total_share)
        ):
            raise ValueError("invalid combined total or shares")
        h, hi = _component(hh, sh)
        p, pi = _component(payroll, sp)
        weighted = [(a*u+b*v)/(a+b) for a, b, u, v in product(
            *map(_display_interval, (hh, payroll, sh, sp)))]
        bounds = min(weighted), max(weighted)
        actual = _display_interval(total_share)
        if max(actual[0], bounds[0]) > min(actual[1], bounds[1]):
            raise ValueError("memo component shares inconsistent with displayed combined share")
        amounts[option] = h, p, hi, pi
        output.append({
            "option": option,
            "top1_hhcc_musd": str(h),
            "top1_ept_musd": str(p),
            "top1_combined_musd": str(h+p),
            "implied_combined_share_per_mille": str((h+p)*1000/combined),
            "implied_combined_share_display_interval_per_mille": _range_record(bounds),
            "printed_combined_share_per_mille": total_share,
        })

    pairs = []
    for a, b in combinations(amounts, 2):
        h0, p0, hi0, pi0 = amounts[a]
        h1, p1, hi1, pi1 = amounts[b]
        h, p = h1 - h0, p1 - p0
        h_bounds, p_bounds = _subtract(hi1, hi0), _subtract(pi1, pi0)
        ratio_bounds = None
        if h_bounds[1] < 0 < p_bounds[0] or p_bounds[1] < 0 < h_bounds[0]:
            ratios = [-y/x for x, y in product(h_bounds, p_bounds)]
            ratio_bounds = _range_record((min(ratios), max(ratios)))
        pairs.append({
            "option_b_minus_a": [b, a],
            "hhcc_loss_coefficient_musd": str(h),
            "ept_loss_coefficient_musd": str(p),
            "hhcc_coefficient_display_interval_musd": _range_record(h_bounds),
            "ept_coefficient_display_interval_musd": _range_record(p_bounds),
            "tie_hhcc_over_ept_loss_fraction_if_ept_positive": str(-p/h) if h*p < 0 else None,
            "tie_ratio_display_interval_if_robustly_opposite": ratio_bounds,
        })
    return {
        "schema": "institutional-lab/oregon-health-finance-loss/v1",
        "units": "millions of dollars on the memo's static 2022 basis, not receipts or 2032 projections",
        "rounding": "independent half-unit envelopes for totals and percentages, not uncertainty estimates",
        "options": output,
        "pairs": pairs,
    }


def replay(pdf_dir=None):
    raw = SOURCE.read_bytes()
    data = json.loads(raw)
    if pdf_dir is not None:
        verify_pdfs(data, pdf_dir)
    return {"source_projection_sha256": sha256(raw).hexdigest(), **build(data)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf-dir", type=Path, help="optionally re-extract from both pinned PDFs")
    parser.add_argument("--output", type=Path, help="new path, never overwritten")
    args = parser.parse_args()
    payload = json.dumps(replay(args.pdf_dir), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(payload, end="")
    else:
        with args.output.open("x") as handle:
            handle.write(payload)


if __name__ == "__main__":
    main()
