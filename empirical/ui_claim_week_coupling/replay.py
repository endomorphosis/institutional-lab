"""Contrast date-aligned weekly claim loads with pairings of the same margins."""
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re

from .freeze import DATES, MAP, SOURCE, STATES, YEARS, render


HERE = Path(__file__).resolve().parent
OBS = HERE / "observations.json"
CAPS = (15000, 30000, 60000, 100000)


def coupling_excess(a, b, cap):
    """Exact mean excess; the product baseline is not an observed pairing."""
    if not len(a) == len(b) or not a or any(type(x) is not int or x < 0 for x in (*a, *b, cap)):
        raise ValueError("need equal nonempty margins and nonnegative integers")

    def excess(pairs, n):
        return Fraction(sum(max(0, x + y - cap) for x, y in pairs), n)

    n = len(a)
    sa, sb = sorted(a), sorted(b)
    low = excess(zip(sa, reversed(sb), strict=True), n)
    high = excess(zip(sa, sb, strict=True), n)
    same = excess(zip(a, b, strict=True), n)
    independent = excess(product(a, b), n**2)
    if not low <= same <= high or not low <= independent <= high:
        raise ArithmeticError("pairing exceeds marginal permutation bounds")
    return {
        "date_aligned": str(same),
        "independent_empirical_product": str(independent),
        "sharp_permutation_range": [str(low), str(high)],
        "observed_weeks_with_excess": sum(x + y > cap for x, y in zip(a, b, strict=True)),
    }


def build(raw):
    data = json.loads(raw)
    if (data["schema"] != "institutional-lab/eta-539-or-wa/v1"
            or data["source"] != SOURCE or data["map"] != MAP
            or not re.fullmatch(r"[a-f0-9]{64}", data["source_sha256"])):
        raise ValueError("unexpected observation provenance")
    rows = data["rows"]
    if tuple(r["week_ending"] for r in rows) != DATES or any(
            set(r) != {"week_ending", *STATES}
            or any(type(r[s]) is not int or r[s] < 0 for s in STATES) for r in rows):
        raise ValueError("rows must be complete and sorted with valid counts")
    result = {}
    for y in YEARS:
        within = [r for r in rows if r["week_ending"][:4] == str(y)]
        a, b = ([r[s] for r in within] for s in STATES)
        index = max(range(len(within)), key=lambda i: a[i] + b[i])
        result[str(y)] = {
            "aligned_weeks": len(within),
            "state_initial_claim_totals": dict(zip(STATES, (sum(a), sum(b)), strict=True)),
            "matched_peak_week": within[index],
            "matched_peak_combined_count": a[index] + b[index],
            "sum_of_separate_peaks": max(a) + max(b),
            "capacity_sensitivity": {str(c): coupling_excess(a, b, c) for c in CAPS},
        }
    return {
        "schema": "institutional-lab/ui-claim-week-coupling/v1",
        "source": SOURCE,
        "source_sha256": data["source_sha256"],
        "projection_sha256": sha256(raw).hexdigest(),
        "scope": "regular initial claim arrivals; excess uses hypothetical combined weekly limits",
        "years": result,
    }


if __name__ == "__main__":
    print(render(build(OBS.read_bytes())), end="")
