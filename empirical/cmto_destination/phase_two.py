"""Phase 2 CMTO replication of separate placement and destination accounting."""
import json

from empirical.cmto_destination import replay

# Displayed rates and robust effect SEs per 1,000, not household counts.
CONTROL = (125, 658)
ARMS = {
    "incentivized_information": (214, 893, 64, 68),
    "reduced_services": (263, 823, 65, 72),
    "full_services": (533, 897, 69, 66),
}


def arm_summary(high, any_lease, high_se, any_se):
    control = replay.marginals(*CONTROL)
    treatment = replay.marginals(high, any_lease)
    lo, hi = replay.bounds(control[1], treatment[0], 1000)
    return {
        "outcomes_per_thousand": treatment,
        "effects_per_thousand": {
            "high": high - CONTROL[0],
            "any": any_lease - CONTROL[1],
            "other": treatment[1] - control[1],
        },
        "published_effect_standard_errors_per_thousand": {"high": high_se, "any": any_se},
        "other_to_high_sharp_bounds": (lo, hi),
        "other_to_high_endpoint_witnesses": tuple(
            replay.joint_witness(control, treatment, 1, 0, n) for n in (lo, hi)
        ),
        "no_lease_to_high_sharp_bounds": replay.bounds(control[2], treatment[0], 1000),
        "no_lease_to_any_sharp_bounds": replay.bounds(control[2], any_lease, 1000),
        "any_to_no_lease_sharp_bounds": replay.bounds(CONTROL[1], treatment[2], 1000),
    }


def full_services_frontier(gain_any):
    """Minimize other-to-high at fixed no-lease-to-any in the full arm.

    All control high leases remain high and all newly leasing households
    take the high destination. This is a feasible coupling, not a claim
    that this is what happened or that nobody lost a voucher lease.
    """
    lower, upper = replay.bounds(342, 897, 1000)
    if not lower <= gain_any <= upper:
        raise ValueError("gain outside feasible full-arm range")
    return [[125, 0, 0], [408 - gain_any, 364, gain_any - 239],
            [gain_any, 0, 342 - gain_any]]


def report():
    phase_one = replay.report()["per_thousand"]
    phase_two = {name: arm_summary(*values) for name, values in ARMS.items()}
    effects = phase_two["full_services"]["effects_per_thousand"]
    return {
        "scope": "two separate experiments; rounded point-estimate bounds are not intervals for sampling uncertainty",
        "source_pdf": replay.SOURCE,
        "source_panels": {"high": "Figure 8", "any": "Appendix Figure 10A"},
        "analysis_sample_n": 287,
        "states": replay.STATES,
        "control_outcomes_per_thousand": replay.marginals(*CONTROL),
        "versus_phase_two_control": phase_two,
        "full_services_joint_lower_frontier": {
            "sum_floor_per_thousand": 408,
            "gain_any_range_per_thousand": (239, 342),
            "endpoint_witnesses": [full_services_frontier(g) for g in (239, 342)],
        },
        "full_services_phase_two_minus_phase_one_point_effects_per_thousand": {
            "high": effects["high"] - phase_one["high_opportunity_difference"],
            "any": effects["any"] - phase_one["any_voucher_lease_difference"],
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=1, sort_keys=True))
