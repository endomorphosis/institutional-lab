"""Independent NumPy check, reading the pinned histogram and not the assay."""
import hashlib
import json
from pathlib import Path

import numpy as np


def main():
    source = (Path(__file__).resolve().parents[2]
              / "empirical/colorado_audit_exports/report.json").read_bytes()
    if hashlib.sha256(source).hexdigest() != "1ba67b799ae3210799edb957ed829b6a15478ac0533adbb36bd65cbe955e7c6a":
        raise RuntimeError("unexpected source")
    source_counts = json.loads(source)["round_2"]
    histogram = source_counts["cards_by_number_of_comparison_rows"]
    weights = np.repeat([int(k) for k in histogram], list(histogram.values()))
    if len(weights) != 5553 or weights.sum() != 191363:
        raise RuntimeError("source totals do not reconcile")

    rng = np.random.default_rng(917041)
    draws = np.stack([rng.choice(len(weights), 100, replace=False) for _ in range(50000)])
    costs = weights[draws] + 10
    heavy = costs >= 40
    report = {"trials": len(draws), "oracle_heavy_share": float(heavy.mean()), "caps": {}}
    for cap in (250, 1000, 4400, 4450, 4700):
        # A remaining-budget state machine across columns, rather than prefix sums.
        remaining = np.full(len(draws), cap)
        active = np.ones(len(draws), dtype=bool)
        observed = np.zeros(len(draws), dtype=int)
        observed_heavy = observed.copy()
        for i in range(draws.shape[1]):
            active &= costs[:, i] <= remaining
            remaining -= np.where(active, costs[:, i], 0)
            observed += active
            observed_heavy += active & heavy[:, i]
        report["caps"][cap] = {
            "mean_completed": float(observed.mean()),
            "pooled_heavy_share": int(observed_heavy.sum()) / int(observed.sum()),
        }
    if not report["caps"][250]["pooled_heavy_share"] < 0.81 < report["oracle_heavy_share"]:
        raise RuntimeError("independent check did not reproduce reversal")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
