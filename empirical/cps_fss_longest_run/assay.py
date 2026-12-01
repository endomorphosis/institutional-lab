"""Sharp longest-run bounds from the frozen CPS food-shortfall count histogram."""

from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from empirical.cps_fss_adjacency.assay import TENURE, YEARS, day_range

SOURCE = Path(__file__).resolve().parents[1] / "cps_fss_adjacency" / "report.json"
SOURCE_SHA256 = "bc559fb8cfeee6ba615a4d544a9eebe6557afed0a21414a754b960b38b1fe70b"
WINDOW = 30
THRESHOLDS = (2, 3, 5, 7, 14)


def longest_bounds(window, lo, hi):
    """Min and max longest positive run in a binary calendar with interval total."""
    if any(type(x) is not int for x in (window, lo, hi)) or not 0 <= lo <= hi <= window or window < 1:
        raise ValueError("Invalid positive-day count interval")
    slots = window - lo + 1
    return (lo + slots - 1) // slots, hi


def summarize(year, group):
    obs, weights = group["count_codes"], group["count_code_weight_units"]
    if (obs.keys() != weights.keys() or any(type(v) is not int or v < 1 for v in (*obs.values(), *weights.values()))
            or sum(obs.values()) != group["affirmative_households"]):
        raise ValueError("Count buckets and affirmative denominator do not reconcile")

    total = sum(weights.values())
    records = []
    for code, weight in weights.items():
        n = int(code)
        days = day_range(year, n)
        records.append((n, obs[code], weight, days, longest_bounds(WINDOW, *days)))

    def bounds(index, transform):
        unweighted = [sum(row[1] * transform(row[index][side]) for row in records) for side in (0, 1)]
        weighted = [sum(row[2] * transform(row[index][side]) for row in records) for side in (0, 1)]
        return {
            "unweighted_numerator_bounds": unweighted,
            "weighted_numerator_bounds": weighted,
            "weighted_bounds": [str(Fraction(v, total)) for v in weighted] if total else None,
        }

    thresholds = {}
    for k in THRESHOLDS:
        def at_least(x):
            return int(x >= k)
        thresholds[str(k)] = {
            "total_days_share": bounds(3, at_least),
            "longest_run_share": bounds(4, at_least),
        }
    adj = thresholds["2"]["longest_run_share"]
    if (adj["unweighted_numerator_bounds"] != group["adjacent_count_bounds"]
            or adj["weighted_bounds"] != group["adjacent_weighted_share_bounds"]):
        raise ValueError("Two-day run does not reconcile with source adjacency")

    return {
        "affirmative_households": group["affirmative_households"],
        "affirmative_weight_units": total,
        "unresolved_follow_up_households": group["unresolved_follow_up"],
        "by_count_code": {
            str(n): {"total_days": list(days), "longest_run": list(run)}
            for n, _, _, days, run in sorted(records)
        },
        "weighted_mean_total_days": bounds(3, int),
        "weighted_mean_longest_run": bounds(4, int),
        "thresholds": thresholds,
    }


def report(source=SOURCE):
    data = source.read_bytes()
    if sha256(data).hexdigest() != SOURCE_SHA256:
        raise ValueError("Frozen CPS aggregate source checksum mismatch")
    data = json.loads(data)
    output = {}
    for year in YEARS:
        wave = data["releases"][str(year)]
        output[str(year)] = {
            "archive_sha256": wave["sha256"],
            "by_tenure": {
                label: summarize(year, wave["by_tenure"][label])
                for label in ("all", *TENURE.values())
            },
        }

    return {
        "schema": "institutional-lab/cps-fss-longest-run/v1",
        "source_report_sha256": SOURCE_SHA256,
        "window_days": WINDOW,
        "scope": "recorded affirmative one-person civilian adult CPS households; pointwise identification, not sampling intervals",
        "releases": output,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
