"""Exact synthetic cross-ownership stress cases for two active destinations."""
from fractions import Fraction as F
import json

from institutional_lab.portfolio_policy_competition import compute
from validation.bilateral_policy_competition.run_checks import residents


def build():
    def panel(inbound, extraction, points):
        scenarios = {}
        for a, b in points:
            result = compute(residents(inbound), admission_slots=(1, 1),
                             extraction_gains=(extraction, extraction),
                             local_shares=(F(1, 2), F(1, 2)), rival_shares=(a, b))
            scenarios[f"{a},{b}"] = dict(
                input_sha256=result["input_sha256"], passive_shares=result["passive_shares"],
                unilateral_extraction_deltas=result["nash_set"]["deviation_endpoints"],
                pure_nash=result["nash_set"]["pure_nash_profiles"],
                strict_pure=result["strict_pure_profiles"],
                equilibrium_cells=result["nash_set"]["equilibrium_cells"],
                realized_profiles={p: dict(enterprise=row["enterprise_receipts"],
                                           controller_payoff=row["controller_payoffs"],
                                           resident_utility=row["resident_net_utilities"])
                                   for p, row in result["outcomes"].items()})
        return scenarios

    return dict(schema="institutional-lab/portfolio-policy-competition-examples/v1",
                positive_incoming=panel(4, 3, [(0, 0), (F(1, 8), F(1, 8)),
                    (F(1, 4), F(1, 4)), (F(3, 8), F(3, 8)), (F(1, 2), 0)]),
                negative_incoming=panel(-4, 5, [(0, 0), (F(1, 8), F(1, 8)),
                    (F(1, 4), F(1, 4))]),
                role="synthetic finite-game mechanism check, no ownership or migration data fitted")


if __name__ == "__main__":
    print(json.dumps(build(), indent=2, sort_keys=True))
