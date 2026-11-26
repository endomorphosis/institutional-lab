"""Sharp bounds on additional two-option funding without parcel microdata."""
from fractions import Fraction as F
import json

from .oregon_parcel_compression import matched


def captured(lift, slack):
    """Assume zero baseline compression and identical nonnegative claim lift."""
    lift, slack = F(lift), tuple(map(F, slack))
    if lift < 0 or not slack or min(slack) < 0:
        raise ValueError("requires nonnegative lift and slack on at least one parcel")
    return sum(min(s, lift) for s in slack)


def bounds(count, total_slack, lift, target):
    if type(count) is not int or count < 1:
        raise ValueError("count must be a positive integer")
    total, lift, target = map(F, (total_slack, lift, target))
    if min(total, lift, target) < 0:
        raise ValueError("slack, lift, and target must be nonnegative")
    lower, upper = min(total, lift), min(total, count*lift)
    # Construct an upper witness by filling successively, retaining any
    # leftover on the final parcel. This works on an integer grid as well.
    packed = []
    remaining = total
    for _ in range(count-1):
        step = min(remaining, lift)
        packed.append(step)
        remaining -= step
    packed.append(remaining)
    return {
        "parcels": count, "known_total_slack": total, "common_claim_lift": lift,
        "minimum_net_increment": lower, "maximum_net_increment": upper,
        "lower_slack_witness": [total]+[F(0)]*(count-1), "upper_slack_witness": packed,
        "target": target,
        "funding_class": ("guaranteed" if lower >= target else
                          "impossible" if upper < target else "distribution_dependent"),
    }


def report():
    modeled = {}
    for label, market_values in (("balanced", (161000, 161000)),
                                 ("uneven", (157000, 165000))):
        a = matched(market_values)
        modeled[label] = {
            "modeled_real_market_values": market_values,
            "slack_above_unchanged_baseline": [x["before"]["option_headroom"]-120 for x in a["rows"]],
            "net_parks_increment_after_reimbursement": a["net_parks_increment"],
        }
    return {
        "statute_for_parcel_context": "https://www.oregonlegislature.gov/bills_laws/ors/ors310.html",
        "synthetic_cases_no_baseline_compression": modeled,
        "synthetic_aggregate_only_identification": {
            str(target): bounds(2, 80, 60, target) for target in (60, 70, 80, 81)
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=1, sort_keys=True, default=str))
