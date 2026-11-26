"""Sharp incremental levy-support bounds given an observed exit headcount."""

import json

from empirical.regional_tax_base.regional_exit_composition import ExposureClass, assay as composition
from empirical.regional_tax_base.regional_exit_routing import _classify
from empirical.regional_tax_base.same_roll_levy_bounds import _exact


def assay(classes, inside_slots, outside_slots, y, *, pool_share, origin_weight,
          local_base, distributed_base, target, local_ceiling, prior_rate,
          owner_per_levy, nonfiscal_per_move, gain):
    """Hold target and the two rates fixed between restraint and deviation.

    The last two owner loss channels are additive assumptions. Rate-limited
    levy support is not realized collections, and reserves are not modeled.
    """
    p, w, b, d, t, c, r, k, n, g = map(_exact, (
        pool_share, origin_weight, local_base, distributed_base, target,
        local_ceiling, prior_rate, owner_per_levy, nonfiscal_per_move, gain,
    ))
    if min(b, d, t, c, r, k, n, g) < 0:
        raise ValueError("negative fiscal or owner parameter")
    if r * d > t:
        raise ValueError("baseline areawide levy exceeds target; negative local levy not modeled")

    routes = composition(
        classes, inside_slots, outside_slots, y, pool_share=p, origin_weight=w,
        owner_value_per_capacity=0, nonfiscal_loss_per_move=0, gain=0,
    )
    # A departure costs A its local portion on either route. A loses its
    # allocation-weighted share of the pooled portion only on an outside route.
    local_loss = (1 - p) * routes["whole_cohort_exposure"]
    distributed_loss = tuple(p * w * x for x in routes["outside_exposure_bounds"])
    if local_loss > b or distributed_loss[1] > d:
        raise ValueError("route envelope exceeds baseline capacity in a levy component")

    baseline_limit = c * b + r * d
    baseline_supported = min(t, baseline_limit)
    limit_loss = tuple(c * local_loss + r * x for x in distributed_loss)
    # Supported amounts decline as the underlying capacity loss increases.
    supported = tuple(min(t, baseline_limit - x) for x in limit_loss)
    incremental = tuple(baseline_supported - x for x in supported)
    other_loss = n * routes["completed_incremental_moves"]
    private = tuple(other_loss + k * x for x in incremental)
    score_lo, score_hi = g - private[1], g - private[0]
    return {
        "outside_allocation_lowest_then_highest_exposure":
            routes["outside_allocation_lowest_then_highest_exposure"],
        "outcome": _classify(score_lo, score_hi),
        "local_capacity_loss": local_loss,
        "distributed_capacity_loss_bounds": distributed_loss,
        "sum_capacity_loss_bounds": routes["origin_public_capacity_loss_bounds"],
        "baseline_levy_limit": baseline_limit,
        "baseline_levy_supported": baseline_supported,
        "baseline_target_shortfall": t - baseline_supported,
        "deviation_levy_limit_loss_bounds": limit_loss,
        "deviation_levy_supported_bounds": supported[::-1],
        "deviation_target_shortfall_bounds": tuple(t - x for x in supported),
        "incremental_levy_support_loss_bounds": incremental,
        "other_private_loss": other_loss,
        "owner_continuation_loss_bounds": private,
        "owner_deviation_advantage_bounds": (score_lo, score_hi),
    }


def report():
    classes = (ExposureClass("1/2", 0, 0, 50), ExposureClass("3/2", 0, 0, 50))
    settings = dict(pool_share="2/5", origin_weight="3/8", local_base=400,
                    distributed_base=100, target=215, owner_per_levy=1,
                    nonfiscal_per_move=0, gain=1)

    def evaluate(c, r, **changes):
        overrides = {**settings, **changes}
        return {"local_ceiling": c, "prior_rate": r, **changes,
                **assay(classes, 50, 80, 67, local_ceiling=c, prior_rate=r, **overrides)}

    return {
        "scope": "Synthetic matched routes and rate ceilings, not statutory limits, receipts, or owner exposures.",
        "common_inputs": settings,
        "mover_class_counts_and_exposure": ((50, "1/2"), (50, "3/2")),
        "slots_inside_outside": (50, 80),
        "observed_outside_moves": 67,
        "cases": {
            "equal_rate_loose": evaluate("0.51", "0.51"),
            "equal_rate_boundary": evaluate("0.50", "0.50"),
            "equal_rate_tight": evaluate("0.49", "0.49"),
            "same_headroom_local_low": evaluate("0.40", "0.90"),
            "same_headroom_local_high": evaluate("0.60", "0.10"),
            "baseline_already_short": evaluate("0.40", "0.40"),
            "null_owner_exposure": evaluate("0.49", "0.49", owner_per_levy=0),
            "independent_private_loss": evaluate("0.51", "0.51", nonfiscal_per_move="1/50"),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
