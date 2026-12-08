"""Assay displayed assignment contrasts without substituting legal endpoints."""

from dataclasses import dataclass
from fractions import Fraction as F
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
PAIRS = (
    ("district_judgment", "district_actual"),
    ("district_writ", "district_actual"),
    ("housing_judgment", "housing_complaint_actual"),
    ("housing_writ", "housing_complaint_actual"),
    ("housing_judgment", "housing_all_actual"),
    ("housing_writ", "housing_all_actual"),
    ("district_judgment", "district_weighted_actual"),
    ("district_writ", "district_weighted_actual"),
)


@dataclass(frozen=True)
class Endpoint:
    id: str
    site: str
    scope: str
    weight: str
    endpoint: str
    treated: int
    control: int
    locator: str

    def __post_init__(self):
        if any(type(x) is not int or not 0 <= x <= 100 for x in (self.treated, self.control)):
            raise ValueError("rates must be exact integer display percentages")
        if self.endpoint not in ("actual", "judgment", "writ"):
            raise ValueError("unknown endpoint")

    @property
    def contrast(self):
        return self.treated - self.control


def display_error_band(displayed):
    return max(F(0), F(displayed) - F(1, 2)), min(F(100), F(displayed) + F(1, 2))


def signed_sum_bounds(terms):
    lo = hi = F(0)
    for sign, value in terms:
        a, b = display_error_band(value)
        lo += a if sign == 1 else -b
        hi += b if sign == 1 else -a
    return lo, hi


def comparison(legal, actual):
    if legal.endpoint == "actual" or actual.endpoint != "actual":
        raise ValueError("expected legal endpoint then actual possession")
    result = {"legal": legal.id, "actual": actual.id}
    reasons = [name for name in ("site", "scope", "weight")
               if getattr(legal, name) != getattr(actual, name)]
    if reasons:
        return {**result, "status": "incompatible_published_scope", "mismatches": reasons}
    terms = ((1, legal.treated), (-1, legal.control),
             (-1, actual.treated), (1, actual.control))
    lo, hi = signed_sum_bounds(terms)
    direction = "positive" if 0 < lo else "negative" if hi < 0 else "not_strict"
    return {**result, "status": "same_published_scope",
            "proxy_minus_actual_pp": legal.contrast - actual.contrast,
            "display_only_bounds_pp": [str(lo), str(hi)],
            "display_only_strict_sign": direction}


def build(source):
    if source["schema"] != 1:
        raise ValueError("wrong source schema")
    rows = [Endpoint(**o) for o in source["rows"]]
    by_key = {r.id: r for r in rows}
    if len(by_key) != len(rows):
        raise ValueError("duplicate observation")
    return {"schema": 1,
            "endpoint_contrasts_pp": {r.id: r.contrast for r in rows},
            "comparisons": [comparison(by_key[p], by_key[a]) for p, a in PAIRS],
            "note": "Published assignment margins; display tolerance is not sampling uncertainty."}


def render():
    return (json.dumps(build(json.loads((HERE / "source.json").read_bytes())),
                       sort_keys=True, indent=2) + "\n").encode()


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("usage: python -m validation.counsel_possession.assay")
    sys.stdout.buffer.write(render())
