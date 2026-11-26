"""Measure 5 local-option clipping and a two-fund reimbursement counterfactual."""
from fractions import Fraction as F
import json

LAW = "https://www.oregonlegislature.gov/bills_laws/ors/ors310.html"
COUNCIL = "https://www.portland.gov/council/documents/resolution/adopted/37710"
REPORT = "https://www.portland.gov/parks/2024-25-parks-levy-annual-report"


def parcel(market_value, nonoption, parks, children):
    """Inputs are dollar claims already allocated to this parcel and category."""
    market, base, park, child = map(F, (market_value, nonoption, parks, children))
    if min(market, base, park, child) < 0:
        raise ValueError("parcel values and tax claims must be nonnegative")
    cap = market / 100
    headroom = max(F(0), cap-base)
    options = park+child
    factor = min(F(1), headroom/options) if options else F(1)
    return {"cap": cap, "nonoption_charge": min(base, cap), "option_headroom": headroom,
            "parks_charge": park*factor, "children_charge": child*factor,
            "joint_option_charge": options*factor}


def matched(market_values, target=70):
    """Increase only the Parks option with same AV and stack on all parcels."""
    market_values, target = tuple(map(F, market_values)), F(target)
    if not market_values or target < 0:
        raise ValueError("fixture requires parcels and a nonnegative target")
    rows = []
    for market in market_values:
        old, new = parcel(market, 1450, 80, 40), parcel(market, 1450, 140, 40)
        children_loss = old["children_charge"] - new["children_charge"]
        gross_delta = new["parks_charge"] - old["parks_charge"]
        rows.append({"rmv": market, "assessed_value": 100_000, "before": old, "after": new,
                     "parks_gross_increment": gross_delta,
                     "children_loss_reimbursed": children_loss,
                     "parks_net_increment": gross_delta-children_loss})
    total = sum(row["parks_net_increment"] for row in rows)
    # Deliberately incorrect pooled-headroom proxy for this comparison.
    headroom = sum(row["before"]["option_headroom"] for row in rows)
    count = len(rows)
    return {"rows": rows, "total_rmv": sum(market_values), "total_av": 100_000 * count,
            "old_joint_options": sum(row["before"]["joint_option_charge"] for row in rows),
            "new_joint_options": sum(row["after"]["joint_option_charge"] for row in rows),
            "modeled_reimbursement": sum(row["children_loss_reimbursed"] for row in rows),
            "net_parks_increment": total, "expansion_target": target,
            "unfunded_expansion": max(0, target-total),
            "pooled_headroom_proxy_increment": min(headroom, 180*count)-min(headroom, 120*count)}


def report():
    return {
        "law": LAW,
        "portland_reported_actual_not_inferred_from_fixture": {
            "resolution": COUNCIL, "annual_report": REPORT, "fiscal_year": "2024–25",
            "parks_to_childrens_levy_compression_payment_dollars": 454638,
        },
        "synthetic": {"balanced_rmv": matched((161000, 161000)),
                      "uneven_rmv": matched((157000, 165000))},
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=1, sort_keys=True, default=str))
