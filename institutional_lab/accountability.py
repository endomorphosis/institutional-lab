"""Exact one-deviation accountability model, not a model of regime collapse.

All quantities are stipulated in a common payoff unit. A risk-neutral officeholder
compares compliance (incremental payoff zero) with diversion. Detection causes a
penalty and loss of continuation value. No probability is estimated from data.
"""
from dataclasses import dataclass, fields
from fractions import Fraction
from itertools import product


def _rational(value, name):
    """Reject binary floating point and booleans instead of silently rounding."""
    if type(value) not in (int, str, Fraction):
        raise TypeError(f"{name} must be an int, Fraction, or rational string")
    try:
        result = Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"{name} must be a finite rational") from exc
    return result


@dataclass(frozen=True)
class Accountability:
    """r is net private gain; q is detection probability.

    Penalty L and discounted lost continuation delta*V are incurred together upon
    detection. Costs already in r must not be deducted again. q captures effective
    detection AND enforceability; discovery without consequences does not count.
    """
    r: Fraction
    q: Fraction
    L: Fraction
    delta: Fraction
    V: Fraction

    def __post_init__(self):
        for field in fields(self):
            value = _rational(getattr(self, field.name), field.name)
            if value < 0:
                raise ValueError(f"{field.name} must be nonnegative")
            if field.name in ("q", "delta") and value > 1:
                raise ValueError(f"{field.name} must be at most one")
            object.__setattr__(self, field.name, value)

    @property
    def loss_if_detected(self):
        return self.L + self.delta * self.V

    @property
    def expected_loss(self):
        return self.q * self.loss_if_detected

    @property
    def deviation_advantage(self):
        return self.r - self.expected_loss

    @property
    def decision(self):
        advantage = self.deviation_advantage
        return "divert" if advantage > 0 else "comply" if advantage < 0 else "indifferent"

    def report(self):
        loss = self.loss_if_detected
        # Minimum detection probability for weak deterrence (compliance can tie).
        # None means that no detection probability can deter a positive gain
        # when detection carries zero loss. Values >1 are deliberately not clipped.
        threshold = self.r / loss if loss else (Fraction(0) if self.r == 0 else None)
        return {
            "parameters": {f.name: getattr(self, f.name) for f in fields(self)},
            "loss_if_detected": loss,
            "expected_loss": self.expected_loss,
            "deviation_advantage": self.deviation_advantage,
            "decision": self.decision,
            "weak_deterrence_threshold_q": threshold,
            "weak_deterrence_feasible": threshold is not None and threshold <= 1,
        }


def diversion_ledger(transfer, concealment_cost=0, production_damage=0):
    """Illustrative unweighted accounting before any detection penalties.

    A transfer from residents to the ruler is not itself an aggregate loss.
    Concealment and production damage are explicitly assumed real losses, in
    common value units, not a calibrated physical-resource transaction.
    Distributional welfare weights and institutional replacement are absent.
    """
    values = {name: _rational(value, name) for name, value in (
        ("transfer", transfer), ("concealment_cost", concealment_cost),
        ("production_damage", production_damage))}
    if any(value < 0 for value in values.values()):
        raise ValueError("ledger inputs must be nonnegative")
    transfer, conceal, damage = (values[k] for k in values)
    return {**values, "ruler_change": transfer - conceal,
            "residents_change": -transfer - damage,
            "aggregate_change": -conceal - damage}


def sensitivity_grid(*, gains=(0, 1, 3, 5, 10),
                     detection=(0, "1/4", "1/2", "3/4", 1),
                     penalties=(0, 2, 5), delta="9/10", V=5):
    """Enumerate deterministic exact incentives; not a stochastic population run."""
    return [Accountability(r, q, L, delta, V).report()
            for r, q, L in product(gains, detection, penalties)]


def named_controls():
    """Political names are metadata only: same parameters yield same incentive."""
    rows = []
    for label, q in product(("hereditary executive", "elected executive"), (0, "1/2", 1)):
        rows.append({"label": label, **Accountability(3, q, 2, "9/10", 5).report()})
    return rows


def exact_json(value):
    """JSON-ready tree with exact rational quantities represented as strings."""
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {key: exact_json(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [exact_json(item) for item in value]
    return value


def accountability_experiment():
    rows = sensitivity_grid()
    return exact_json({
        "schema": "institutional-lab/accountability/v1",
        "kind": "deterministic_incentive_sensitivity_not_population_simulation",
        "assumptions": [
            "Risk-neutral one-deviation comparison in common payoff units",
            "Compliance has incremental payoff zero",
            "r is net private gain before detection consequences",
            "Effective detection q causes penalty L and loss delta*V",
            "All parameters are illustrative, not empirical estimates",
            "Political labels do not enter payoff calculations",
        ],
        "scope": "Incentive compatibility only; not institutional collapse, ESS, or genetic fitness",
        "counts": {decision: sum(row["decision"] == decision for row in rows)
                   for decision in ("divert", "comply", "indifferent")},
        "grid": rows,
        "label_controls": named_controls(),
        "transfer_only": diversion_ledger(10),
        "real_losses": diversion_ledger(10, 2, 3),
    })
