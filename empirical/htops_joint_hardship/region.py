"""Decompose paired HTOPS hardship co-reporting by released Census region."""

from argparse import ArgumentParser
from fractions import Fraction as F
import json
from math import sqrt
from pathlib import Path

from .assay import REGIONS, SHA, SOURCE, source_aggregate

PAIRED = ((False, False), (True, False), (False, True), (True, True))
EFFECTS = ("pooled_gap", "within_region", "between_region")


def decompose(tables):
    """Compute the identity on one weight set, discarding zero-mass strata."""
    by_region = {}
    n = food = temp = both = 0
    standardized_product_total = F(0)
    for group, table in tables.items():
        nn, fy, ty, jy = (table[p] for p in PAIRED)
        nr = nn + fy + ty + jy
        if nr == 0:
            continue
        fr, tr = fy + jy, ty + jy
        n, food, temp, both = n + nr, food + fr, temp + tr, both + jy
        product = F(fr * tr, nr**2)
        standardized_product_total += nr * product
        by_region[group] = {
            "weight_scaled": nr, "food": F(fr, nr), "temperature": F(tr, nr),
            "joint": F(jy, nr), "gap": F(jy, nr) - product,
        }
    if not n:
        raise ValueError("no positively weighted paired responses")
    pooled_product = F(food * temp, n**2)
    standardized_product = standardized_product_total / n
    joint = F(both, n)
    return {
        "pooled_gap": joint - pooled_product,
        "within_region": joint - standardized_product,
        "between_region": standardized_product - pooled_product,
    }, by_region


def interval(center, replicates):
    se = sqrt(float(F(4, 80) * sum((x - center)**2 for x in replicates)))
    est = float(center)
    return {
        "estimate": est, "replicate_standard_error": se,
        "normal_90_interval": (est - 1.645 * se, est + 1.645 * se),
    }


def summarize(counts, tables):
    groups = tuple(REGIONS.values())
    if set(tables) != set(groups) or any(len(tables[g]) != 81 for g in groups):
        raise ValueError("expected four regions and 81 household weight sets each")
    (full, detail), *rep = (
        decompose({g: tables[g][i] for g in groups}) for i in range(81)
    )
    total = sum(row["weight_scaled"] for row in detail.values())
    by_region = {
        g: {
            "released_n": sum(counts[g].values()),
            "paired_n": sum(counts[g][p] for p in PAIRED),
            "paired_weight_share_of_national": float(F(d["weight_scaled"], total)),
            "paired_point_estimates": {
                k: float(d[k]) for k in ("food", "temperature", "joint", "gap")
            },
        }
        for g, d in detail.items()
    }
    return {
        "schema": "institutional-lab/htops-hardship-regions/v1",
        "source_url": SOURCE, "source_zip_sha256": SHA,
        "unit": "complete-case occupied household reports; four released Census regions",
        "national_decomposition": {
            k: interval(full[k], [estimates[k] for estimates, _ in rep]) for k in EFFECTS
        },
        "regions": by_region,
    }


def report(path):
    return summarize(*source_aggregate(path, stratify_region=True))


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("zip_path", type=Path)
    print(json.dumps(report(p.parse_args().zip_path), sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
