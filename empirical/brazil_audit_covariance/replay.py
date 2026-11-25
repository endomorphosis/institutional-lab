"""Inspect paired estimate draws for the Brazil audit outcomes, not microdata."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from math import fsum, isclose, sqrt
from pathlib import Path
from statistics import stdev

RELEASE = "7bb57ee4d523612be2a95fc1648efb7b5e1b0911"
ARCHIVE_SHA256 = "38011064cbc6f4af2b896c063279113fd82d0192629fdd6d1a44c001a89016df"
ARCHIVE_BYTES = 96_639
ARCHIVE_PATH = "data/covariance/S05-B01.npz"
ARCHIVE_URL = f"https://raw.githubusercontent.com/peterdhull/twfe-replication/{RELEASE}/{ARCHIVE_PATH}"
OUTCOMES = ("crackdown", "conviction", "legal_action")
SOURCE_SPECIFICATIONS = (
    "AUDITS-T4-C1-CRACKDOWN", "AUDITS-T4-C3-CONVICTION", "AUDITS-T4-C5-LEGAL-ACTION",
)
BASELINE = {"TWFE": (0, 6, 12), "CSA": (1, 7, 13), "BJS": (4, 10, 16)}
WEIGHTS = {
    "legal_action_minus_conviction": (0, -1, 1),
    "legal_action_minus_crackdown": (-1, 0, 1),
    "mean_conviction_and_legal_action": (0, 0.5, 0.5),
}


def contrast(point, draws, covariance, weights):
    """Use the covariance block and independently check the draw-by-draw SE."""
    def weighted(row):
        return fsum(w * y for w, y in zip(weights, row, strict=True))

    value = weighted(point)
    n = len(weights)
    variance = fsum(weights[i] * covariance[i][j] * weights[j]
                    for i in range(n) for j in range(n))
    diag_variance = fsum(weights[i] ** 2 * covariance[i][i] for i in range(n))
    if variance < -1e-15 or diag_variance < 0:
        raise ValueError("Negative variance in covariance block")
    se = sqrt(max(0, variance))
    direct = stdev(weighted(row) for row in draws)
    if not isclose(se, direct, rel_tol=1e-10, abs_tol=1e-10):
        raise ValueError("Paired draws and quadratic-form standard errors disagree")
    diagonal_se = sqrt(diag_variance)
    return {"point": value, "paired_se": se, "draw_se": direct,
            "normal_95_pointwise": [value - 1.96 * se, value + 1.96 * se],
            "zero_offdiagonal_se_diagnostic": diagonal_se,
            "zero_offdiagonal_to_paired_se_ratio": diagonal_se / se if se else None}


def verified_bytes(path):
    with Path(path).open("rb") as handle:
        blob = handle.read(ARCHIVE_BYTES + 1)
    if len(blob) != ARCHIVE_BYTES or sha256(blob).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("Expected pinned Hull S05-B01 archive; byte count or SHA-256 differs")
    return blob


def replay(path):
    blob = verified_bytes(path)
    # Optional only for replaying the external binary archive.
    import numpy as np
    with np.load(BytesIO(blob), allow_pickle=False) as data:
        if set(data.files) != {"point", "draws", "covariance"}:
            raise ValueError("Unexpected archive arrays")
        point, draws, covariance = (data[name] for name in ("point", "draws", "covariance"))
    if (point.shape, draws.shape, covariance.shape) != ((18,), (999, 18), (18, 18)):
        raise ValueError("Unexpected dimensions")
    if not all(np.issubdtype(arr.dtype, np.floating) and np.isfinite(arr).all()
               for arr in (point, draws, covariance)):
        raise ValueError("Expected finite floating-point estimates")
    if not np.allclose(covariance, np.cov(draws, rowvar=False, ddof=1), rtol=0, atol=1e-12):
        raise ValueError("Archived covariance does not match sample covariance of draws")

    def rounded(value):
        if isinstance(value, (float, np.floating)):
            return round(float(value), 12)
        if isinstance(value, list):
            return [rounded(x) for x in value]
        if isinstance(value, dict):
            return {key: rounded(v) for key, v in value.items()}
        return value

    blocks = {}
    for name, indices in BASELINE.items():
        p, d = point[list(indices)], draws[:, indices]
        c = covariance[np.ix_(indices, indices)]
        ses = np.sqrt(c.diagonal())
        r = c / np.outer(ses, ses)
        blocks[name] = rounded({
            "coordinate_ids": [f"S05-B01-C{i+1:04d}" for i in indices],
            "point": p.tolist(),
            "standard_errors": ses.tolist(),
            "covariance": c.tolist(),
            "correlation": r.tolist(),
            "contrasts": {label: contrast(p, d, c, w) for label, w in WEIGHTS.items()},
        })
    return {
        "source": {"repository": "peterdhull/twfe-replication", "commit": RELEASE,
                   "block": "S05-B01", "archive_path": ARCHIVE_PATH,
                   "archive_sha256": ARCHIVE_SHA256, "bootstrap_draws": 999},
        "unit": "each outcome's own archived standard deviation",
        "diagnostic_not_calibrated": ["original raw outcome effects", "event overlap",
                                      "conditional sanctions", "regime effects"],
        "outcomes_in_matrix_order": list(OUTCOMES),
        "source_specifications_in_matrix_order": list(SOURCE_SPECIFICATIONS),
        "contrast_weights": WEIGHTS,
        "estimators": blocks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="pinned S05-B01.npz (see benchmark documentation)")
    args = parser.parse_args()
    print(json.dumps(replay(args.archive), indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
