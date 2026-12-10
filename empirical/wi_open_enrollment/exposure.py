"""Exact sensitivity of signed fund exposure, with a separate synthetic offer fixture."""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from empirical.wi_open_enrollment.replay import HERE, read_projection, sign
from institutional_lab.expiring_exit_offer import compare_offer

PROJECTION_SHA256 = "ccb2a3dc4e568818339f4d8527b2465e75db1cffcab7e116086429946bc24548"
SIGNS = ("negative", "zero", "positive")


def crossing(f10: int, f27: int) -> Fraction | None:
    if type(f10) is not int or type(f27) is not int:
        raise TypeError("fund margins must be integer cents")
    if f27:
        weight = Fraction(-f10, f27)
        if 0 <= weight <= 1:
            return weight
    return None


def account_profiles(rows):
    by_code = {}
    for row in rows:
        code = row["district_code"]
        if type(code) is not int or code in by_code:
            raise ValueError("invalid or duplicate district code")
        k = ("f10_revenue_cents", "f10_adjusted_expense_cents", "f27_revenue_cents", "f27_expense_cents")
        rev10, exp10, rev27, exp27 = values = tuple(row[name] for name in k)
        if any(type(x) is not int or x < 0 for x in values):
            raise ValueError("expected nonnegative integer booked entries")
        f10, f27 = rev10-exp10, rev27-exp27
        by_code[code] = (row["appendix_district"], f10, f27)
    return dict(sorted(by_code.items()))


def common_weight_profile(accounts):
    cuts = {Fraction(0), Fraction(1)}
    counts = Counter()
    boundary = []
    for code, (name, f10, f27) in accounts.items():
        t = crossing(f10, f27)
        if t is not None:
            cuts.add(t)
            kind = "endpoint_tie" if t in (0, 1) else "strict_sign_switch"
            boundary.append({"district_code": code, "district": name, "f10_cents": f10,
                             "f27_cents": f27, "weight": str(t), "kind": kind})
        elif (f10, f27) == (0, 0):
            kind = "always_zero"
        else:
            kind = "always_" + sign(f10)
        counts[kind] += 1
    cuts = sorted(cuts)

    def histogram(w):
        signs = Counter(sign(f10+w*f27) for _, f10, f27 in accounts.values())
        return {s: signs[s] for s in SIGNS}

    return {
        "classification": {k: counts[k] for k in ("always_negative", "always_positive",
            "always_zero", "endpoint_tie", "strict_sign_switch")},
        "finite_boundaries": boundary,
        "endpoint_and_tie_weights": [{"weight": str(w), **histogram(w)} for w in cuts],
        "open_intervals": [{"left": str(lo), "right": str(hi), "witness": str((lo+hi)/2),
                            **histogram((lo+hi)/2)} for lo, hi in zip(cuts, cuts[1:])],
        "cents_by_fund_statewide": [sum(row[j] for row in accounts.values()) for j in (1, 2)],
    }


def offer_fixture(f10: int, f27: int, c_loss: int, gain: int):
    # This is a hypothetical attributed change for route B, not the observed
    # book balance of a district treated as an incremental cost of one move.
    t = crossing(2*gain-c_loss+f10, f27)
    points = {Fraction(0), Fraction(1, 4), Fraction(1)}
    if t is not None:
        points.add(t)
    if (b_zero := crossing(f10, f27)) is not None:
        points.add(b_zero)
    out = []
    for w in sorted(points):
        b_net = f10 + w*f27
        for deadline in (0, 1):
            # compare_offer takes integer accounting units. Scale monetary
            # arguments only; resident utility and offer probabilities stay fixed.
            d = b_net.denominator
            row = compare_offer(p=Fraction(1, 2), b=4, c=10, deadline=deadline,
                                early_tie="accept", loss_b=-b_net.numerator,
                                loss_c=d*c_loss, gain=d*gain)
            out.append({"weight_f27": str(w), "deadline": "live" if deadline else "short",
                        "hypothetical_b_net_cents": str(b_net), "draw_routes": row["branches"],
                        "resident": row["resident"], "exit_given_extraction": row["exit_probability"],
                        "owner_margin_cents": str(Fraction(row["owner_margin"])/d),
                        "owner_comparison": row["owner"]})
    return {"f10_cents": f10, "f27_cents": f27, "route_c_owner_loss_cents": c_loss,
            "extraction_gain_cents": gain, "live_tie_weight": str(t) if t is not None else None,
            "rows": out}


def report():
    p = HERE / "projection.csv"
    if sha256(p.read_bytes()).hexdigest() != PROJECTION_SHA256:
        raise ValueError("unrecognized historical projection")
    accounts = account_profiles(read_projection(p))
    observed = common_weight_profile(accounts)
    if len(accounts) != 421 or observed["cents_by_fund_statewide"] != [0, 0]:
        raise ValueError("unmatched district count or fund totals")
    return {"schema": "institutional-lab/wi-fund-exposure/v1",
            "source_projection_sha256": PROJECTION_SHA256,
            "districts": len(accounts), "booked_balance_sensitivity": observed,
            "synthetic_offer_weights": offer_fixture(-555500, 1374400, 1000000, 600000),
            "synthetic_zero_private_link": offer_fixture(0, 0, 0, 600000),
            "scope": {"bank_receipts_observed": False, "weight_estimated": False,
                      "private_owner_pass_through_observed": False,
                      "incremental_district_effect_estimated": False,
                      "causal_or_regime_effect_estimated": False}}


def render():
    return json.dumps(report(), indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path)
    p = cli.parse_args().output
    if p is None:
        print(render(), end="")
    else:
        with p.open("x", encoding="utf-8") as out:
            out.write(render())
