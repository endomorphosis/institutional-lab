"""Bilateral exit competition when policy controllers hold claims on rival receipts."""
from fractions import Fraction

from .bilateral_policy_competition import RESULT_BITS, _exact, _pair, evaluate_bilateral_competition
from .empirical_exit_game import _hash, _jsonable
from .policy_mixed_equilibria import PROFILES, solve_two_policy_game

SCHEMA = "institutional-lab/portfolio-policy-competition/v1"


def compute(residents, *, admission_slots, extraction_gains,
            local_shares=(1, 1), rival_shares=(0, 0), policy_biases=(0, 0)):
    """Controllers choose one jurisdiction's policy but value both receipt streams.

    Controller i owns local_shares[i] of i and rival_shares[i] of 1-i.
    In each jurisdiction the remaining shares belong to passive claimholders.
    """
    local = _pair(local_shares, "local residual shares")
    rival = _pair(rival_shares, "rival residual shares")
    bias = _pair(policy_biases, "private policy biases")
    passive = tuple(1-local[i]-rival[1-i] for i in (0, 1))
    if min(*local, *rival, *passive) < 0:
        raise ValueError("nonnegative residual shares totaling at most one per jurisdiction required")

    continuation = evaluate_bilateral_competition(residents,
        admission_slots=admission_slots, extraction_gains=extraction_gains)
    enterprise = {
        profile: tuple(Fraction(v) for v in continuation["outcomes"][profile]["owner_payoffs"])
        for profile in PROFILES}
    base = {profile: tuple(bias[i] if profile[i] == "X" else Fraction(0) for i in (0, 1))
            for profile in PROFILES}

    def value(x):
        return _exact(x, "portfolio accounting", RESULT_BITS)

    payoffs = {}
    outcomes = {}
    for profile in PROFILES:
        v = enterprise[profile]
        retained = tuple(value(local[i]*v[i]) for i in (0, 1))
        external = tuple(value(rival[i]*v[1-i]) for i in (0, 1))
        remaining = tuple(value(passive[i]*v[i]) for i in (0, 1))
        payoffs[profile] = tuple(value(retained[i]+external[i]+base[profile][i]) for i in (0, 1))
        if any(retained[i]+external[1-i]+remaining[i] != v[i] for i in (0, 1)):
            raise ArithmeticError("jurisdiction receipt allocation did not reconcile")
        outcomes[profile] = dict(enterprise_receipts=v, local_controller_receipts=retained,
                                 rival_controller_receipts=external, passive_receipts=remaining,
                                 private_payoffs=base[profile], controller_payoffs=payoffs[profile],
                                 final_jurisdiction=continuation["outcomes"][profile]["final_jurisdiction"],
                                 resident_net_utilities=continuation["outcomes"][profile]["resident_net_utilities"])
    for profile, row in outcomes.items():
        deviations = []
        for i in (0, 1):
            alternative = profile[:i]+("R" if profile[i] == "X" else "X")+profile[i+1:]
            delta = value(payoffs[alternative][i]-payoffs[profile][i])
            own = value(outcomes[alternative]["local_controller_receipts"][i]-row["local_controller_receipts"][i])
            other = value(outcomes[alternative]["rival_controller_receipts"][i]-row["rival_controller_receipts"][i])
            private = value(base[alternative][i]-base[profile][i])
            if delta != own+other+private:
                raise ArithmeticError("deviation components did not reconcile")
            deviations.append(dict(alternative=alternative, local_receipt_change=own,
                                   rival_receipt_change=other, private_change=private, gain=delta))
        row["unilateral_deviations"] = deviations

    nash = solve_two_policy_game(payoffs)
    pure = [p for p, row in outcomes.items() if all(d["gain"] <= 0 for d in row["unilateral_deviations"])]
    if pure != nash["pure_nash_profiles"]:
        raise ArithmeticError("pure equilibrium checks disagree")
    inputs = dict(continuation=continuation["inputs"], local_shares=local, rival_shares=rival,
                  private_policy_biases=bias)
    return _jsonable(dict(schema=SCHEMA, input_sha256=_hash(inputs), inputs=inputs, passive_shares=passive,
                          outcomes=outcomes, nash_set=nash,
                          strict_pure_profiles=[p for p, row in outcomes.items()
                                                if all(d["gain"] < 0 for d in row["unilateral_deviations"])],
                          empirical_data_used=False, whole_society_validated=False))
