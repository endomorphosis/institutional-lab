"""Conditional owner-incentive frontiers under partial exposure to an odds shock."""
from fractions import Fraction as Q
import json
from pathlib import Path

HERE = Path(__file__).parent


def exact(*values):
    if any(type(v) not in (int, Q) for v in values):
        raise ValueError("Inputs must be exact rational numbers")


def share(x):
    exact(x)
    if not 0 <= x <= 1:
        raise ValueError("Share must be exact and in [0, 1]")
    return Q(x)


def interval(zero_gap, gain, known_loss, unresolved_loss, coverage, unresolved_ratio):
    """Hold inside responses fixed; thin the known origins proportionally."""
    c, u = share(coverage), share(unresolved_ratio)
    low, high = known_loss
    exact(zero_gap, gain, low, high, unresolved_loss)
    if gain <= 0 or not 0 <= low <= high or unresolved_loss < 0:
        raise ValueError("Invalid receipt or loss bounds")
    after_residual = zero_gap-gain*u*unresolved_loss
    return (after_residual-gain*c*high, after_residual-gain*c*low)


def threshold(zero_gap, gain, known_loss, unresolved_loss, unresolved_ratio):
    """Signs are strict; raw cutoffs can lie outside the coverage domain."""
    u = share(unresolved_ratio)
    low, high = known_loss
    exact(zero_gap, gain, low, high, unresolved_loss)
    if not 0 < low <= high or unresolved_loss < 0 or gain <= 0:
        raise ValueError("Positive covered-route bounds and receipt gain required")
    budget = Q(zero_gap)/gain-u*unresolved_loss
    return dict(extract_if_coverage_below=budget/high, reform_if_coverage_above=budget/low)


def synthetic_nonfocal_mass(focal, k, u):
    """A finite anonymous row that realizes loss u*(1-k)*focal, or its limit."""
    u = share(u)
    exact(focal, k)
    if focal < 0 or not 0 < k < 1:
        raise ValueError("Invalid unresolved row or odds multiplier")
    if focal == 0:
        return Q(0)
    if u == 1:
        return None
    return Q(k)*focal*u/(1-u)


def choice(bounds):
    low, high = bounds
    return "extract" if low > 0 else "reform" if high < 0 else "sign_not_certified"


def evaluate():
    source = json.loads((HERE/"origin_bounds.json").read_text())
    premium = Q(source["premium"])
    rows, witnesses = [], []
    for r in source["runs"]:
        focal, k, ext = r["focal"], Q(r["multiplier"]), r["exterior_bounds"]
        full = r["exterior_baseline"]
        known = (full-Q(ext["upper"]), (1-k)*ext["covered"])
        unresolved = (1-k)*ext["remainder"]
        gain = 1+premium
        zero_gap = Q(r["county_heterogeneous_gap"][0])+gain*(known[1]+unresolved)
        frozen = [Q(x) for x in r["county_heterogeneous_gap"]]
        if (interval(zero_gap, gain, known, unresolved, 1, 1)[0] != frozen[0]
            or interval(zero_gap, gain, known, unresolved, 1, 0)[1] != frozen[1]):
            raise ValueError("Prior full-exposure bounds did not reproduce")
        rows.append(dict(focal=focal, multiplier=k, gap_when_exterior_unchanged=zero_gap,
                         known_flow=ext["covered"], unresolved_flow=ext["remainder"],
                         known_full_loss=known, unresolved_loss_at_limit=unresolved,
                         thresholds=[dict(unresolved_loss_ratio=u, **threshold(
                             zero_gap, gain, known, unresolved, u))
                                      for u in (Q(0), Q(1, 2), Q(9, 10), Q(1))]))
        if k == Q(9, 10):
            for label, c, u in (
                ("moderate_finite_unresolved_response", Q(1), Q(1, 2)),
                ("strong_finite_unresolved_response", Q(1), Q(9, 10)),
                ("half_coverage_strong_finite_response", Q(1, 2), Q(9, 10)),
            ):
                bounds = interval(zero_gap, gain, known, unresolved, c, u)
                witnesses.append(dict(focal=focal, scenario=label,
                                      covered_exposure_fraction=c, unresolved_loss_ratio=u,
                                      anonymous_row_nonfocal_mass=synthetic_nonfocal_mass(
                                          ext["remainder"], k, u),
                                      extraction_gap=bounds, choice=choice(bounds)))
    return dict(schema="institutional-lab/irs-exposure-frontier/v1", premium=premium,
                parameter_scope="stipulated coverage and unresolved response, not estimated",
                rows=rows, witnesses=witnesses)


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True, default=str))
