"""National HTOPS joint hardship on a common occupied-household weight base."""
import argparse
from collections import Counter
import csv
from decimal import Decimal, InvalidOperation
from fractions import Fraction as F
from hashlib import sha256
from io import TextIOWrapper
import json
from math import sqrt
from pathlib import Path
from zipfile import ZipFile

SOURCE = "https://www2.census.gov/programs-surveys/demo/datasets/hhp/2026/topical/HTOPS_HPS_2609_CSV.zip"
SHA = "eae8f567749b56eeb967ac72073c36030ebab1ff860fe23ecd8d6d7d43b1b0e2"
MAIN = "HTOPS_HPS_2609_PUF.csv"
REPLICATES = "HTOPS_HPS_2609_REPWGT_PUF.csv"
SCALE = 10**14
FOOD = {"1.0": False, "2.0": False, "3.0": True, "4.0": True, "-99.0": None}
TEMPERATURE = {"1.0": True, "2.0": False, "-99.0": None}
REGIONS = {"1.0": "Northeast", "2.0": "Midwest", "3.0": "South", "4.0": "West"}
ORDER = (False, True, None)
PAIRS = tuple((a, b) for a in ORDER for b in ORDER)


def weight(s):
    """Parse the released decimals to exact scaled integers, with no rounding."""
    try:
        value = Decimal(s)
    except InvalidOperation as exc:
        raise ValueError("invalid household weight") from exc
    if not value.is_finite() or value < 0:
        raise ValueError("invalid household weight")
    n, d = value.as_integer_ratio()
    scaled, rem = divmod(n * SCALE, d)
    if rem:
        raise ValueError("household weight exceeds released decimal precision")
    return scaled


def rows(stream, fields):
    reader = csv.DictReader(stream)
    names = reader.fieldnames or []
    if not set(fields) <= set(names) or len(names) != len(set(names)):
        raise ValueError("missing or duplicated CSV columns")
    for r in reader:
        if None in r or any(r[k] is None for k in fields):
            raise ValueError("malformed CSV row")
        yield tuple(r[k] for k in fields)


def aggregate(main, replicates, n_replicates=80, *, stratify_region=False):
    """Uniquely join IDs and retain only aggregate answer/weight cells."""
    by_id = {}
    groups = tuple(REGIONS.values()) if stratify_region else (None,)
    fields = ("SCRAMID", "HWEIGHT", "FD_SUFF", "HSE_TEMP")
    if stratify_region:
        fields += ("REGION",)
    counts = {g: Counter() for g in groups}
    for ident, w, food, temp, *region in rows(main, fields):
        if not ident or ident in by_id:
            raise ValueError("empty or duplicate response ID")
        if food not in FOOD or temp not in TEMPERATURE:
            raise ValueError("unexpected response code for an all-respondent item")
        if stratify_region and region[0] not in REGIONS:
            raise ValueError("unexpected Census region code")
        group = REGIONS[region[0]] if stratify_region else None
        pair = (FOOD[food], TEMPERATURE[temp])
        counts[group][pair] += 1
        by_id[ident] = (weight(w), pair, group)

    totals = {
        g: [{pair: 0 for pair in PAIRS} for _ in range(1 + n_replicates)]
        for g in groups
    }
    columns = tuple(f"HWEIGHT{i}" for i in range(1 + n_replicates))
    for ident, w, *rep in rows(replicates, ("SCRAMID", *columns)):
        if ident not in by_id:
            raise ValueError("duplicate or unmatched replicate ID")
        primary, pair, group = by_id.pop(ident)
        if primary != weight(w):
            raise ValueError("full sample and replicate-file base weights differ")
        totals[group][0][pair] += primary
        for i, s in enumerate(rep, start=1):
            totals[group][i][pair] += weight(s)
    if by_id:
        raise ValueError("missing replicate IDs")

    if stratify_region:
        return counts, totals
    return counts[None], totals[None]


def measures(cells):
    neither, f, t, both = (cells[a, b] for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)))
    paired = neither + f + t + both
    eligible = sum(cells.values())
    if not paired or not eligible:
        raise ValueError("no positively weighted paired responses")
    food, temp = F(f + both, paired), F(t + both, paired)
    joint = F(both, paired)
    possible = cells[True, None] + cells[None, True] + cells[None, None]
    gap = F(both * neither - f * t, paired**2)
    return {
        "food": food, "temperature": temp,
        "joint": joint, "independent_product": food * temp,
        "joint_minus_independent": gap,
        "paired_weight_share": F(paired, eligible),
        "joint_among_eligible_lower": F(both, eligible),
        "joint_among_eligible_upper": F(both + possible, eligible),
    }


def summarize(counts, tables):
    if len(tables) != 81:
        raise ValueError("expected full household weights and 80 replicate weights")
    full, *rep = map(measures, tables)
    keys = ("food", "temperature", "joint", "independent_product", "joint_minus_independent")
    estimates = {}
    for k in keys:
        center = full[k]
        var = F(4, 80) * sum((m[k] - center)**2 for m in rep)
        se = sqrt(float(var))
        ci = (float(center) - 1.645 * se, float(center) + 1.645 * se)
        estimates[k] = {
            "estimate": float(center), "replicate_standard_error": se,
            "normal_90_interval": ci,
        }
    cats = {False: "no", True: "yes", None: "missing"}
    return {
        "schema": "institutional-lab/htops-joint-hardship/v1",
        "source_url": SOURCE, "source_zip_sha256": SHA, "panel": "September 2026 cross-section",
        "weight": "HWEIGHT; HWEIGHT0 reconciled by SCRAMID; HWEIGHT1 through HWEIGHT80",
        "response_cells": {
            f"{cats[a]}/{cats[b]}": {"n": counts[a, b], "weight_scaled": tables[0][a, b]}
            for a, b in PAIRS
        },
        "scaled_weight_unit": "10^-14",
        "eligible_n": sum(counts.values()),
        "paired_n": sum(n for (a, b), n in counts.items() if a is not None and b is not None),
        "paired_weight_share": float(full["paired_weight_share"]),
        "paired_design_estimates": estimates,
        "missing_only_joint_among_eligible": {
            "lower": float(full["joint_among_eligible_lower"]),
            "upper": float(full["joint_among_eligible_upper"]),
        },
        "unit": "reports by occupied households, not people or synchronized events",
    }


def source_aggregate(path, *, stratify_region=False):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("unexpected September 2026 Census CSV ZIP bytes")
    with ZipFile(path) as z, TextIOWrapper(z.open(MAIN), encoding="utf-8-sig", newline="") as m, \
            TextIOWrapper(z.open(REPLICATES), encoding="utf-8-sig", newline="") as r:
        return aggregate(m, r, stratify_region=stratify_region)


def report(path):
    return summarize(*source_aggregate(path))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("zip_path", type=Path)
    args = p.parse_args()
    print(json.dumps(report(args.zip_path), sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
