"""Mixed-action minimax regret on the archived CPS exit-decision diagnostic."""
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

from institutional_lab.empirical_exit_game import _jsonable
from institutional_lab.robust_exit_decision import decision, exact

ARCHIVE = Path(__file__).resolve().parents[2] / "validation/robust_exit_decision/report.json"
ARCHIVE_SHA = "b81d9e66fa943d432830485054b946b7375cd577011c669bc182166d38ecd7d0"


def mixed_choice(lower, upper, gain):
    """Probability of extraction chosen before the value and before an independent draw."""
    pure = decision(lower, upper, gain)
    a, b = pure["retain_worst_regret"], pure["extract_worst_regret"]
    p = a / (a + b) if a + b else F(0)
    return dict(extract_probability=p, mixed_worst_regret=max((1 - p) * a, p * b),
                pure_worst_regret=pure["worst_regret"], pure_action=pure["action"])


def expected_regret(value, gain, extract_probability):
    value, gain, p = map(exact, (value, gain, extract_probability))
    if not 0 <= p <= 1:
        raise ValueError("extraction probability outside [0, 1]")
    return (1 - p) * max(F(0), gain - value) + p * max(F(0), value - gain)


def evaluate(path=ARCHIVE):
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != ARCHIVE_SHA:
        raise ValueError("frozen robust exit report hash mismatch")
    archive = json.loads(raw)
    cases = []
    for row in archive["records"]:
        for scenario in row["scenarios"]:
            lower, upper = F(scenario["lower"]), F(scenario["upper"])
            observed = F(row["observed_value"])
            covered = lower <= observed <= upper
            for gain, old_choice in zip(archive["gains"], scenario["actions"], strict=True):
                choice = mixed_choice(lower, upper, gain)
                if choice["pure_action"] != old_choice:
                    raise ValueError("archived pure comparator did not reconcile")
                evaluated_mixed = expected_regret(observed, gain, choice["extract_probability"])
                evaluated_pure = expected_regret(observed, gain, int(old_choice == "extract"))
                if covered and evaluated_mixed > choice["mixed_worst_regret"]:
                    raise ValueError("covered target exceeds mixed worst-case regret")
                cases.append(dict(origin_month=row["origin_month"], state=row["state"],
                                  method=row["method"], radius=scenario["radius"], gain=gain,
                                  origin_stock_weight=F(row["origin_stock_weight"]), covered=covered,
                                  **choice, evaluated_mixed_regret=evaluated_mixed,
                                  evaluated_pure_regret=evaluated_pure))
    groups = {}
    n_months = len({c["origin_month"] for c in cases})
    for method in archive["summary"]["equal_state"]:
        groups[method] = {}
        for radius in archive["radii"]:
            selected = [c for c in cases if (c["method"], c["radius"]) == (method, radius)]
            weights = ("equal_state", "origin_stock")
            summaries = {}
            for weight in weights:
                def mean(field):
                    return sum(c[field] * (F(1, 3) if weight == "equal_state"
                                           else c["origin_stock_weight"])
                               for c in selected) / (n_months * len(archive["gains"]))
                summaries[weight] = {k: mean(k) for k in (
                    "mixed_worst_regret", "pure_worst_regret",
                    "evaluated_mixed_regret", "evaluated_pure_regret")}
            groups[method][radius] = dict(
                cases=len(selected),
                interior_mixes=sum(0 < c["extract_probability"] < 1 for c in selected),
                observed_strictly_better=sum(c["evaluated_mixed_regret"] < c["evaluated_pure_regret"]
                                             for c in selected),
                observed_strictly_worse=sum(c["evaluated_mixed_regret"] > c["evaluated_pure_regret"]
                                            for c in selected),
                summary=summaries)
    return dict(schema="institutional-lab/mixed-exit-regret/v1", archive_sha256=digest, groups=groups,
                cases=cases, scope="Retrospective archive replay under a stipulated binary payoff and "
                                   "value fixed independently of the draw; not a policy or empirical fit.")


if __name__ == "__main__":
    print(json.dumps(_jsonable(evaluate()), indent=2, sort_keys=True))
