"""Replay billed portability rows and stress an unobserved absorbed channel."""
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
SOURCE = {
    "url": "https://www.pahrc.org/wp-content/uploads/2025/07/Testing_Performance_Measures_for_the_Moving_To_Work_Program_Report.pdf",
    "filename": "mtw-portability-abt.pdf", "bytes": 324915,
    "sha256": "bfe9bb3d818dfe15d3aa445592175332762b11e0ee8d82f1c0ebc5aa1e66994c",
    "publication": "Abt Associates / PAHRC, July 25, 2017",
    "pages": [31, 50], "table": "Exhibit 12", "data": "HUD FY 2013 and FY 2014 VMS",
}
ROWS = (
    ("out", "mean_count", "228.2", "172.7", "55.5", "122.7", "222.7"),
    ("out", "median_count", "64.0", "75.3", "-11.3", None, None),
    ("out", "mean_share_pct", "2.6", "3.1", "-0.5", "2.7", "3.6"),
    ("in", "mean_count", "251.3", "130.7", "120.6", "85.1", "176.2"),
    ("in", "median_count", "137.6", "22.3", "115.3", None, None),
    ("in", "mean_share_pct", "4.3", "3.2", "1.1", "2.2", "4.1"),
)
ROW_NAMES = ("mean_count", "median_count", "mean_share_pct")
ROUNDING_HALF_BP = 5


def verify_pdf(path):
    raw = path.read_bytes()
    if len(raw) != SOURCE["bytes"] or sha256(raw).hexdigest() != SOURCE["sha256"]:
        raise ValueError("not the pinned Abt PDF")

    def layout(page, mode="-layout"):
        p = str(page)
        return subprocess.check_output(["pdftotext", mode, "-f", p, "-l", p,
                                        str(path), "-"], text=True)

    table = layout(31).split("Sources:", 1)[0]
    if ("Exhibit 12: Portability" not in table
            or not re.search(r"\(n=38\)\s+\(n=118\)", table)):
        raise ValueError("missing source exhibit or cohort labels")
    for name, title in (("out", "Port-Outs"), ("in", "Port-Ins")):
        body = table.split(title, 1)[1]
        if name == "out":
            body = body.split("Port-Ins", 1)[0]
        # The count interval's separating hyphen has spaces; a signed gap does not.
        found = [tuple(x) for line in body.splitlines()
                 if len(x := re.findall(r"-?\d+\.\d", line)) >= 3]
        expected = [tuple(x for x in r[2:] if x is not None) for r in ROWS if r[0] == name]
        if found != expected:
            raise ValueError("pinned source table does not match transcription")
    if ("have been absorbed by the receiving agency are not available" not in layout(31)
            or not re.search(r"number of vouchers\s+administered by the PHA", layout(50, "-raw"), flags=re.I)):
        raise ValueError("missing source disclosure of numerator or denominator")
    return ROWS


def inclusive_band(mtw_bp, comparison_bp, added_difference_bp, half_bp=ROUNDING_HALF_BP):
    """Closed conservative display band for compatible fixed-reference measures."""
    if any(type(x) is not int for x in (mtw_bp, comparison_bp, added_difference_bp, half_bp)):
        raise ValueError("expected integer basis points")
    if half_bp < 0 or not (half_bp <= mtw_bp <= 10000 - half_bp
                            and half_bp <= comparison_bp <= 10000 - half_bp):
        raise ValueError("display rounding intervals must lie in [0,10000]")
    delta = mtw_bp - comparison_bp + added_difference_bp
    return delta - 2 * half_bp, delta + 2 * half_bp


def sign_of_band(lo, hi):
    return "positive" if lo > 0 else "negative" if hi < 0 else "not_strictly_identified"


def _direction(direction):
    selected = [r for r in ROWS if r[0] == direction]
    if tuple(r[1] for r in selected) != ROW_NAMES:
        raise ValueError("wrong source row set")
    rows = {}
    for _, k, mtw, other, gap, lo, hi in selected:
        if F(mtw) - F(other) != F(gap):
            raise ValueError("displayed source contrast does not reconcile")
        rows[k] = dict(mtw=mtw, comparison=other, difference=gap,
                       comparison_only_90_pct_interval=None if lo is None else [lo, hi])
    _, _, a, b, *_ = selected[-1]
    a, b = int(F(a) * 100), int(F(b) * 100)
    lo, hi = inclusive_band(a, b, 0)
    shifts = [0, 40, 50, 60, 61] if direction == "out" else [0, -100, -110, -120, -121]
    cases = []
    for shift in shifts:
        x, y = inclusive_band(a, b, shift)
        cases.append(dict(absorbed_mtw_minus_comparison_bp=shift,
                          band_bp=[x, y], strict_sign=sign_of_band(x, y)))
    return {
        "published": rows,
        "hypothetical_fixed_reference_denominator": {
            "units": "basis points (100 bp = 1 percentage point)",
            "billed_gap_using_arm_display_rounding_only_bp": [lo, hi],
            "positive_guaranteed_only_if_absorbed_difference_strictly_above_bp": -lo,
            "negative_guaranteed_only_if_absorbed_difference_strictly_below_bp": -hi,
            "scenarios": cases,
        },
    }


def report():
    return {
        "schema": "institutional-lab/mtw-billed-portability/v1", "source": SOURCE,
        "mtw_agencies": 38, "comparison_agencies": 118,
        "port_outs": _direction("out"), "port_ins": _direction("in"),
        "scope": [
            "Agency-level displayed means, medians and average shares, not participant move rates.",
            "Comparison agencies are weighted; share denominator is voucher stock administered by the agency.",
            "Exhibit omits absorbed ports in both directions; accounting channel is not residential trajectory.",
            "Sensitivity holds reference denominators, weights and snapshot fixed while adding disjoint absorbed numerators.",
            "Rounding uses displayed arm rates only; illustrative absorbed differentials are not estimated.",
            "No CI for completed contrast, causal effect, simulator calibration, nor institutional ranking.",
        ],
    }


def pretty(value):
    return json.dumps(value, indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    print(pretty(report()), end="")
