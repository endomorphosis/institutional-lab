"""Check retrospective transfer of the Furman Exhibit 5 lease-up timing profile."""

import argparse
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree as ET

from empirical.voucher_pha_leaseup.benchmark import pretty

PDF = {
    "url": "https://furmancenter.org/files/Success_Rates_in_the_Housing_Choice_Voucher_Program_508.pdf",
    "filename": "nyu-furman-hcv-search.pdf",
    "bytes": 711841,
    "sha256": "f1bbba67ae363dee79876318a84b48313805663e2e83c055112bd8f5f941d921",
    "page": 11,
    "exhibit": 5,
}
DAYS = (60, 90, 180, 365)
YEARS = (2018, 2022)


def exhibit_rows(raw):
    if len(raw) != PDF["bytes"] or sha256(raw).hexdigest() != PDF["sha256"]:
        raise ValueError("requires the exact Furman report PDF pin")
    page = str(PDF["page"])
    rendered = subprocess.run(
        ["pdftotext", "-f", page, "-l", page, "-bbox", "-", "-"],
        input=raw, capture_output=True, check=True,
    ).stdout
    words = [(w.text or "", Decimal(w.get("xMin")), Decimal(w.get("yMin")))
             for w in ET.fromstring(rendered).iter("{http://www.w3.org/1999/xhtml}word")]
    title = [s for s, _, y in words if 120 <= y <= 132]
    if title != "Exhibit 5: Success rate for different search windows, 2018 and 2022".split():
        raise ValueError("unexpected exhibit heading")
    # Year captions and axis labels are separated from the eight bar labels
    # by their vertical bands. Use x-position, not text reading order.
    captions = sorted((x, int(s)) for s, x, y in words if 142 <= y <= 151 and s in ("2018", "2022"))
    axes = sorted((x, int(s)) for s, x, y in words if 306 <= y <= 317 and s in tuple(map(str, DAYS)))
    bars = sorted((x, int(Decimal(s[:-1])*10)) for s, x, y in words
                  if 165 <= y <= 265 and re.fullmatch(r"[0-9]{1,2}\.[0-9]%", s))
    if (tuple(year for _, year in captions) != YEARS or tuple(day for _, day in axes) != DAYS*2
            or len(bars) != 8 or not axes[0][0] < captions[0][0] < axes[3][0]
            or not axes[4][0] < captions[1][0] < axes[7][0]
            or any(abs(x - page_x) > 8 for (x, _), (page_x, _) in zip(bars, axes, strict=True))):
        raise ValueError("could not match each bar to its year group and elapsed window")
    return dict(zip(YEARS, (tuple(v for _, v in bars[:4]), tuple(v for _, v in bars[4:])), strict=True))


def _corners(per_mille):
    slots = [(Fraction(2*v-1, 2000), Fraction(2*v+1, 2000)) for v in per_mille]
    if len(slots) != 4 or not 0 < slots[0][0] or not slots[-1][1] <= 1 or any(
            a[1] >= b[0] for a, b in zip(slots, slots[1:])):
        raise ValueError("requires four positive cumulative bands that cannot cross")
    return product(*slots)


def _cdf(rates):
    return tuple(q/rates[-1] for q in rates)


def _mass(cdf):
    return tuple(v-u for u, v in zip((0, *cdf[:-1]), cdf, strict=True))


def _measures(a, b):
    ca, cb = _cdf(a), _cdf(b)
    ma, mb = _mass(ca), _mass(cb)
    bin_deltas = tuple(y-x for x, y in zip(ma, mb, strict=True))
    return {
        "early_cdf": ca,
        "late_cdf": cb,
        "early_conditional_bin_mass": ma,
        "late_conditional_bin_mass": mb,
        "late_minus_early_conditional_bin_mass": bin_deltas,
        "conditional_binned_tv": sum(map(abs, bin_deltas))/2,
        "threshold_90_cdf_gap": ca[1] - cb[1],
        "forecast_anchored_to_late_day_365": tuple(b[-1]*q for q in ca),
        "forecast_minus_observed": tuple(b[-1]*q-y for q, y in zip(ca, b, strict=True)),
        "late_day_365_implied_by_each_checkpoint": tuple(y/q for q, y in zip(ca, b, strict=True)),
        "implied_day_365_minus_observed": tuple(y/q-b[-1] for q, y in zip(ca, b, strict=True)),
    }


def _band(values):
    return list(map(str, (min(values), max(values))))


def assess(rows):
    if tuple(sorted(rows)) != YEARS:
        raise ValueError("requires the two published issuance years")
    a, b = (rows[y] for y in YEARS)
    corners = [_measures(x, y) for x, y in product(_corners(a), _corners(b))]
    if any(tuple(z < 0 for z in row["late_minus_early_conditional_bin_mass"]) != (True, True, False, False)
           or not all(z > 0 for z in row["late_minus_early_conditional_bin_mass"][2:])
           or row["conditional_binned_tv"] != row["threshold_90_cdf_gap"] for row in corners):
        raise ValueError("rounding corners do not establish early-versus-late bin separation")
    point = _measures(tuple(Fraction(v, 1000) for v in a), tuple(Fraction(v, 1000) for v in b))
    metrics = {}
    for key, value in point.items():
        if isinstance(value, tuple):
            metrics[key] = {"point": list(map(str, value)), "closed_rounding_bounds": [
                _band([r[key][i] for r in corners]) for i in range(len(value))]}
        else:
            metrics[key] = {"point": str(value), "closed_rounding_bounds": _band([r[key] for r in corners])}
    return {
        "schema": "institutional-lab/furman-leaseup-timing-transfer/v1",
        "source": PDF,
        "elapsed_days": DAYS,
        "published_per_mille": rows,
        "year_used_for_timing_shape": YEARS[0],
        "year_used_for_retrospective_check": YEARS[1],
        "metrics": metrics,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    args = parser.parse_args()
    print(pretty(assess(exhibit_rows(args.pdf.read_bytes()))), end="")


if __name__ == "__main__":
    main()
