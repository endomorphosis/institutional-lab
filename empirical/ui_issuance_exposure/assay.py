"""Partial identification of delay-day exposures in the issued-payment frame."""

from fractions import Fraction
from hashlib import sha256
import json

from empirical.ui_issued_payment_lapse.lapse import (
    BINS, DEFAULT_EXTRACT, GROUPS, SOURCE_SHA256, STATES, YEARS, export, load,
)

COMPACT_SHA256 = "9e7d8e39fb51fe0f7755b957122087773ed601999500266946191e9ffe4f61bb"
WINDOWS = ((0, 30), (14, 30), (0, 70), (30, 70), (0, 90), (70, 90))


def window_days(delay, begin, end):
    """Unissued-clock days in [begin, end), conditional on a specified delay."""
    if (any(type(v) is not int for v in (delay, begin, end))
            or delay < 0 or not 0 <= begin < end):
        raise ValueError("Expected a nonnegative delay and a positive duration window")
    return max(0, min(delay, end) - begin)


def exposure_bounds(counts, begin, end):
    """Sharp bounds for the sum of event-days in a window from fixed bins."""
    if len(counts) != len(BINS) or any(type(v) is not int or v < 0 for v in counts):
        raise ValueError("Expected nonnegative integer counts for the 11 published bins")
    # Monotonicity in delay; an open upper endpoint can reach saturation.
    terms = [(n * window_days(left, begin, end),
              n * window_days(right if right is not None else end, begin, end))
             for n, (left, right) in zip(counts, BINS)]
    return tuple(map(sum, zip(*terms)))


def mean_bounds(row, begin, end):
    if row[0] <= 0 or row[0] != sum(row[1:]):
        raise ValueError("Expected positive reconciled payment count")
    return tuple(Fraction(v, row[0]) for v in exposure_bounds(row[1:], begin, end))


def fixed_mix(by_state, mix, denom):
    return tuple(sum((mix[st] * by_state[st][i] for st in STATES), Fraction(0)) / denom
                 for i in (0, 1))


def label(window):
    return f"{window[0]}_{window[1]}"


def strings(values):
    return list(map(str, values))


def differences(a, b):
    return a[0] - b[1], a[1] - b[0]


def build(data):
    mix = {st: sum(data[2019, st, g][0] for g in GROUPS) for st in STATES}
    denom = sum(mix.values())
    annual = {}
    rates = {}
    for year in YEARS:
        annual[str(year)] = {}
        for group in GROUPS:
            summed = tuple(map(sum, zip(*(data[year, st, group] for st in STATES))))
            exposure = {}
            for begin, end in WINDOWS:
                key = label((begin, end))
                by_state = {st: mean_bounds(data[year, st, group], begin, end) for st in STATES}
                pooled = mean_bounds(summed, begin, end)
                common = fixed_mix(by_state, mix, denom)
                rates[year, group, key] = pooled, common
                exposure[key] = {
                    "observed_event_day_total_bounds": list(exposure_bounds(summed[1:], begin, end)),
                    "observed_event_mix_mean_days": strings(pooled),
                    "fixed_2019_state_mix_mean_days": strings(common),
                }
            annual[str(year)][group] = {"issued_payments": summed[0], "windows": exposure}

    def compare(left, right):
        changes = {}
        for window in WINDOWS:
            key = label(window)
            p, f = rates[left + (key,)]
            q, g = rates[right + (key,)]
            changes[key] = {
                "observed_event_mix_mean_day_difference": strings(differences(p, q)),
                "fixed_2019_state_mix_mean_day_difference": strings(differences(f, g)),
            }
        return changes

    return {
        "schema": "institutional-lab/eta9050-issuance-exposure/v1",
        "input_compact_sha256": COMPACT_SHA256,
        "input_raw_snapshot_sha256": SOURCE_SHA256,
        "scope": "issuance clock on retrospectively issued state UI first payments; not time to spendable cash",
        "windows": {label(window): list(window) for window in WINDOWS},
        "years": annual,
        "later_vs_2019": {
            str(y): {g: compare((y, g), (2019, g)) for g in GROUPS} for y in YEARS if y != 2019
        },
        "interstate_minus_intrastate": {
            str(y): compare((y, "interstate"), (y, "intrastate")) for y in YEARS
        },
    }


def report(source=DEFAULT_EXTRACT):
    if sha256(source.read_bytes()).hexdigest() != COMPACT_SHA256:
        raise ValueError("Frozen duration histogram checksum mismatch")
    data = load(source)
    if sha256(export(data).encode("ascii")).hexdigest() != COMPACT_SHA256:
        raise ValueError("Parsed histogram does not reproduce the exact frozen frame")
    return build(data)


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
