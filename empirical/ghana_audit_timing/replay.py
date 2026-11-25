"""Recompute Ghana's survey-list timing estimates from a pinned Dataverse export."""

import argparse
from collections import defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
import io
import json
from math import sqrt
from pathlib import Path
from random import Random


SOURCE = "https://dataverse.harvard.edu/api/access/datafile/7101208"
SOURCE_SHA256 = "10eed82953bf1f6fb726cabf5cfd2d77c82d8f08e9581b3ed9fd37e2c0d16887"
WAVES = ("baseline", "midline", "endline")
ARMS = ("control", "gas")
CELLS = ((0, 0), (0, 1), (1, 0), (1, 1))
CONTRASTS = ("baseline_to_midline", "midline_to_endline", "baseline_to_endline",
             "early_minus_late")
TRIPLETS = tuple(range(1, 51))
DRAWS = 10_000
SEED = 1


def load_export(raw):
    """Keep only sufficient statistics; do not distribute survey rows."""
    digest = sha256(raw).hexdigest()
    if digest != SOURCE_SHA256:
        raise ValueError(f"Unexpected Dataverse export SHA-256: {digest}")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""), delimiter="\t")
    rows = defaultdict(int)
    clusters = defaultdict(lambda: [[0, 0] for _ in CELLS])
    support = defaultdict(set)
    for row in reader:
        w, triplet, arm = (int(row[k]) for k in ("survey_wave", "triplet", "trt"))
        rows[w, arm] += 1
        support[w].add(triplet)
        if arm == 2 or not row["list_3"] or not row["surveyexp3"]:
            continue
        ballot, count = int(row["list_3"]), int(row["surveyexp3"])
        i = CELLS.index((arm, ballot))
        if not 0 <= count <= 4 + ballot:
            raise ValueError("Count out of range for list version")
        cluster = clusters[w, triplet][i]
        cluster[0] += 1
        cluster[1] += count
    if {w: set(TRIPLETS) for w in range(3)} != dict(support):
        raise ValueError("Expected all 50 original triplet identifiers in each wave")
    return rows, tuple(tuple(clusters[w, t] for t in TRIPLETS) for w in range(3))


def totals(wave, sample):
    """Aggregate list cell counts/sums with one contribution per sampled triplet."""
    n = [0] * len(CELLS)
    s = [0] * len(CELLS)
    for index in sample:
        for i, (count, score) in enumerate(wave[index]):
            n[i] += count
            s[i] += score
    return tuple(zip(n, s))


def list_estimates(cells, divide=Fraction):
    m = [divide(score, count) for count, score in cells]
    return m[1] - m[0], m[3] - m[2]


def contrasts(gaps):
    early, late = gaps[1] - gaps[0], gaps[2] - gaps[1]
    return early, late, gaps[2] - gaps[0], early - late


def bootstrap(clusters, point, *, paired, draws=DRAWS, seed=SEED):
    """Report the paper's point-centered SE convention with fresh seeded draws."""
    if draws < 2:
        raise ValueError("At least two draws are needed")
    rng = Random(seed)
    n = len(TRIPLETS)
    distributions = [[] for _ in CONTRASTS]
    invalid = 0
    for _ in range(draws):
        samples = [[rng.randrange(n) for _ in range(n)] for _ in range(1 if paired else 3)]
        gaps = []
        try:
            for w, cluster in enumerate(clusters):
                control, gas = list_estimates(totals(cluster, samples[0 if paired else w]),
                                              lambda a, b: a / b)
                gaps.append(gas - control)
        except ZeroDivisionError:
            invalid += 1
            continue
        for bucket, estimate in zip(distributions, contrasts(gaps)):
            bucket.append(estimate)
    # The archive has no empty-cell draws at the stated seed. Fail closed rather
    # than silently change the effective sample or the author's denominator.
    if invalid:
        raise ValueError(f"{invalid} bootstrap replicates had an empty list cell")
    output = {}
    for key, p, bucket in zip(CONTRASTS, point, distributions):
        se = sqrt(sum((x - float(p)) ** 2 for x in bucket) / (draws - 1))
        output[key] = {
            "se": round(se, 8),
            "normal_95_interval": [round(float(p) + sign * 1.96 * se, 8) for sign in (-1, 1)],
        }
    return output


def report(raw):
    rows, clusters = load_export(raw)
    waves = {}
    through_time = []
    for w, name in enumerate(WAVES):
        cells = totals(clusters[w], range(len(TRIPLETS)))
        estimates = list_estimates(cells)
        waves[name] = {
            arm: {
                "survey_rows": rows[w, a],
                "list0": {"n": cells[a * 2][0], "sum": cells[a * 2][1]},
                "list1": {"n": cells[a * 2 + 1][0], "sum": cells[a * 2 + 1][1]},
                "estimate": str(estimates[a]),
            }
            for a, arm in enumerate(ARMS)
        }
        through_time.append(estimates[1] - estimates[0])
    point = contrasts(through_time)
    return {
        "source": {"url": SOURCE, "sha256": SOURCE_SHA256, "doi": "10.7910/DVN/3IFDXB",
                   "archive_version": "1.0", "rows_all_arms": sum(rows.values())},
        "waves": waves,
        "difference_in_differences": {
            key: {"exact": str(value), "percentage_points": round(100 * float(value), 8)}
            for key, value in zip(CONTRASTS, point)
        },
        "bootstrap": {
            "draws_per_design": DRAWS, "seed": SEED, "triplets_per_wave": len(TRIPLETS),
            "independent_wave_samples": bootstrap(clusters, point, paired=False),
            "same_triplet_sample_all_waves": bootstrap(clusters, point, paired=True),
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path, help="Pinned Dataverse TAB export")
    args = parser.parse_args()
    print(json.dumps(report(args.export.read_bytes()), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
