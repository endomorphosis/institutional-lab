"""Replay Singh (2024) Table 2 A/B and audit threshold agreement.

Read only scores, testing mode, and design groups from the verified public
replication release. Do not export microdata or run archive scripts.
"""
import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
from zipfile import ZipFile

SUBJECTS = ("math", "telugu", "english")
THRESHOLDS = (50, 75, 90)
ARCHIVE_MEMBER = "Data/Constructed_data/ap_pooled_tablet_paper_retest.dta"
SOURCE_SHA = "f114c0324ae9433c968b39e81bae9afced1bf949ce18e6397404ba2f385a4cd7"
SOURCE_SIZE = 37_747_324
ARCHIVE_SHA = "156b12a8307a0b6d4e10cd3af3be418f5f0f70ad6dc4dddbb573c4ac74760d15"
MODE, CLUSTER, STRATUM = "tabletdata", "clusterid", "MandalName"
DESIGN = (MODE, CLUSTER, STRATUM)
PUBLISHED = {
    "original": {
        "math": ((28.48, 1.068, 37660), (27.55, .985, 37660)),
        "telugu": ((21.49, 1.026, 37481), (20.94, .876, 37481)),
        "english": ((28.55, 1.233, 37849), (27.28, 1.073, 37849)),
    },
    "original_minus_retest": {
        "math": ((19.73, 4.412, 1650), (20.36, 3.345, 1648)),
        "telugu": ((15.99, 3.664, 1640), (13.96, 2.771, 1638)),
        "english": ((17.70, 2.911, 1662), (18.22, 2.437, 1660)),
    },
}


def score_name(kind, subject):
    return f"{kind}_{subject}_per_common"


def read_source(path):
    import pandas as pd

    if path.suffix.lower() == ".zip":
        with ZipFile(path) as archive:
            info = archive.getinfo(ARCHIVE_MEMBER)
            if info.file_size != SOURCE_SIZE:
                raise ValueError("Stata member size mismatch")
            data = archive.read(info)
    else:
        if path.stat().st_size != SOURCE_SIZE:
            raise ValueError("Stata file size mismatch")
        data = path.read_bytes()
    if sha256(data).hexdigest() != SOURCE_SHA:
        raise ValueError("Source SHA-256 mismatch")
    columns = list(DESIGN) + [score_name(k, s) for k in ("csf", "retest") for s in SUBJECTS]
    return pd.read_stata(io.BytesIO(data), columns=columns, convert_categoricals=False)


def sample(frame, columns, adjusted):
    scoped = frame[list(DESIGN) + list(columns)].dropna().copy()
    scoped = scoped.loc[scoped[STRATUM] != ""]
    if adjusted:
        # One student in a stratum cannot contribute identifying variation.
        n = scoped.groupby(STRATUM)[MODE].transform("size")
        scoped = scoped.loc[n > 1]
    if not scoped[MODE].isin((0, 1)).all():
        raise ValueError("Expected observed paper/tablet mode to be binary")
    if any(not scoped[c].between(0, 100).all() for c in columns):
        raise ValueError("Scores must be percentages in [0, 100]")
    return scoped


def fit(scoped, outcome, adjusted):
    """One regressor OLS, with an intercept or stratum FE; cluster CR1."""
    import numpy as np

    paper = scoped[MODE].eq(0).astype(float)
    y = outcome.astype(float)
    if adjusted:
        strata = scoped[STRATUM]
        x = paper - paper.groupby(strata).transform("mean")
        y = y - y.groupby(strata).transform("mean")
        k = strata.nunique() + 1
    else:
        x, y, k = paper - paper.mean(), y - y.mean(), 2
    xx = float(x @ x)
    n, g = len(x), scoped[CLUSTER].nunique()
    if not xx > 0 or not n > k or g < 2:
        raise ValueError("Regression needs variation and residual/cluster degrees of freedom")
    coefficient = float(x @ y) / xx
    components = (x * (y - coefficient * x)).groupby(scoped[CLUSTER]).sum()
    correction = (g / (g - 1)) * ((n - 1) / (n - k))
    se = float(np.sqrt(correction * (components @ components) / (xx * xx)))
    return coefficient, se, n, g


def threshold_table(scoped, original, retest, threshold):
    """Both, official only, retest only, neither, on the identical students."""
    a = scoped[original].ge(threshold)
    b = scoped[retest].ge(threshold)
    return [int(z.sum()) for z in (a & b, a & ~b, ~a & b, ~a & ~b)]


def report(frame):
    replay, paired = {}, {}
    for subject in SUBJECTS:
        original = score_name("csf", subject)
        retest = score_name("retest", subject)
        for panel, cols in [("original", (original,)), ("original_minus_retest", (original, retest))]:
            rows = []
            for adjusted, published in zip((False, True), PUBLISHED[panel][subject], strict=True):
                s = sample(frame, cols, adjusted)
                y = s[original] if len(cols) == 1 else s[original] - s[retest]
                coef, se, n, g = fit(s, y, adjusted)
                displayed = (round(coef, 2), round(se, 3), n)
                if displayed != published:
                    raise ValueError(f"Table 2 {panel}/{subject}/{adjusted}: {displayed} != {published}")
                rows.append([*displayed, g])
            replay.setdefault(panel, {})[subject] = rows
        s = sample(frame, (original, retest), False)
        arms = {}
        for arm, is_tablet in (("paper", 0), ("tablet", 1)):
            subset = s.loc[s[MODE] == is_tablet]
            arms[arm] = {
                "n": len(subset),
                "original_mean": round(float(subset[original].astype(float).mean()), 4),
                "retest_mean": round(float(subset[retest].astype(float).mean()), 4),
                "counts": [threshold_table(subset, original, retest, t) for t in THRESHOLDS],
            }
        fixed = sample(frame, (original, retest), True)
        components = [fit(fixed, z, True)[0]
                      for z in (fixed[original], fixed[retest], fixed[original] - fixed[retest])]
        if abs(components[0] - components[1] - components[2]) > 1e-5:
            raise ArithmeticError("Matched-sample linear decomposition failed")
        paired[subject] = {"arms": arms, "matched_adjusted_paper_coefficients": [round(v, 4) for v in components]}
    return {
        "schema": "institutional-lab/digital-testing-audit/v1",
        "paper_doi": "10.1093/ej/ueae017",
        "replication_doi": "10.5281/zenodo.10727363",
        "source_sha256": SOURCE_SHA,
        "archive_sha256": ARCHIVE_SHA,
        "replay_order": ["unadjusted", "mandal_fixed_effects"],
        "replay_columns": ["paper_minus_tablet_pp", "academic_cluster_cr1_se_pp", "n", "clusters"],
        "table2": replay,
        "thresholds_percent_correct": THRESHOLDS,
        "threshold_count_columns": ["both", "official_only", "retest_only", "neither"],
        "matched_coefficient_columns": ["original_pp", "retest_pp", "original_minus_retest_pp"],
        "paired": paired,
        "scope": "Aggregate replay and illustrative thresholds, not manipulation labels or office retention estimates.",
    }


def render(result):
    return json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="official archive ZIP or its constructed Stata member")
    args = parser.parse_args()
    print(render(report(read_source(args.source))), end="")
