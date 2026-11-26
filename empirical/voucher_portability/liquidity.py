"""Exact host cash threshold for one fully billed, completed move."""
import json

HUD_SOURCE = ("https://www.hud.gov/sites/dfiles/PIH/documents/"
              "HCV_Guidebook_Moves_and_Portability.pdf#page=27")


def replay(amounts, events, headroom):
    """Replay ordered (kind, zero-based period) events in integer cents.

    Every period has a positive payment and one equal reimbursement after
    it. Disbursements are chronological. At ties the caller passes the
    event order explicitly; this fixture does not model advance funding.
    """
    amounts = tuple(amounts)
    if any(type(a) is not int or a <= 0 for a in amounts):
        raise ValueError("payments must be positive integer cents")
    if type(headroom) is not int or headroom < 0:
        raise ValueError("opening headroom must be nonnegative integer cents")
    out = incoming = 0
    next_disbursement = 0
    reimbursed = set()
    min_headroom, first_failure = 0, None
    prefixes = []
    for ordinal, (kind, period) in enumerate(events, 1):
        if type(period) is not int or not 0 <= period < len(amounts):
            raise ValueError("unknown payment period")
        if kind == "disburse":
            if period != next_disbursement:
                raise ValueError("disburse exactly once in period order")
            next_disbursement += 1
            out += amounts[period]
        elif kind == "reimburse":
            if period >= next_disbursement or period in reimbursed:
                raise ValueError("reimburse once, after disbursement")
            reimbursed.add(period)
            incoming += amounts[period]
        else:
            raise ValueError("unknown event kind")
        deficit = out - incoming
        min_headroom = max(min_headroom, deficit)
        if first_failure is None and deficit > headroom:
            first_failure = ordinal
        prefixes.append({"kind": kind, "period": period, "host_prefix_deficit_cents": deficit})
    if len(reimbursed) != len(amounts):
        raise ValueError("schedule must include full settlement")
    return {
        "required_opening_host_headroom_cents": min_headroom,
        "offered_opening_headroom_cents": headroom,
        "first_infeasible_event_1_based": first_failure,
        "feasible_without_credit": first_failure is None,
        "host_disbursement_cents": out,
        "origin_reimbursement_cents": incoming,
        "settled_host_net_cents": out - incoming,
        "prefixes": prefixes,
    }


def report():
    amounts = (80000, 95000, 90000)
    d = [("disburse", i) for i in range(len(amounts))]
    r = [("reimburse", i) for i in range(len(amounts))]
    return {
        "process_reference": HUD_SOURCE,
        "scope": "synthetic matched schedules; not observed lags or a compliance determination",
        "completed_geographic_moves_held_fixed_each": 1,
        "hap_cents_by_period_each": amounts,
        "immediate_after_each": replay(amounts, (e for pair in zip(d, r) for e in pair), 100000),
        "all_after_third": replay(amounts, d + r, 100000),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=1, sort_keys=True))
