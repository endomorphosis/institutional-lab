"""Audit one-choice delay with literal hidden physical and pending states."""
from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "nhs_adaptive_allocation" / "report.json"
PIN = "99844120ae78721c2518379210ebb4e6d8addaead4ca56fd7ad027503b53cd81"
SIZES = (27, 180)
BUDGETS = (1, 2, 4, 8)
SCENARIOS = {f"uncertain_{q.numerator}_{q.denominator}": ((q, (18, 30)), (1-q, (3, 120)))
             for q in (Q(1, 4), Q(1, 2), Q(3, 4))}
SCENARIOS["known_equal"] = ((Q(1), (9, 60)),)


def check(ok):
    if not ok:
        raise ValueError("independent one-choice feedback check failed")


def enumerate_policy(mixture, mode, budget):
    # A fully hidden atom stores remaining counts and last generated outcome.
    # Masses are conditional on all feedback actually received, not on the
    # pending outcome. A draw at choice t reveals the old pending result
    # only after the choice has been committed.
    initial = tuple(sorted(((SIZES, k, -1), prior) for prior, k in mixture))
    finite = mode == "finite"

    @lru_cache(maxsize=None)
    def delayed(steps, atoms):
        if not steps:
            return Q(), None
        values = []
        for pool in (0, 1):
            branches = defaultdict(lambda: defaultdict(Q))
            earned = Q()
            for (sizes, hits, pending), mass in atoms:
                prob = Q(hits[pool], sizes[pool])
                for arrive, p in ((0, 1-prob), (1, prob)):
                    if not p:
                        continue
                    w = mass*p
                    earned += arrive*w
                    s, h = list(sizes), list(hits)
                    if finite:
                        s[pool] -= 1
                        h[pool] -= arrive
                    atom = tuple(s), tuple(h), arrive
                    branches[pending][atom] += w
            for known in branches.values():
                w = sum(known.values())
                conditioned = tuple(sorted((atom, mass/w) for atom, mass in known.items()))
                earned += w*delayed(steps-1, conditioned)[0]
            values.append(earned)
        action = int(values[1] > values[0])
        return values[action], action

    return delayed(budget, initial)


def main():
    raw = BASE.read_bytes()
    check(sha256(raw).hexdigest() == PIN)
    prior = json.loads(raw)
    report = json.loads((HERE / "report.json").read_bytes())
    check(tuple(prior["sizes"]) == tuple(report["sizes"]) == SIZES)
    stats = [0, 0]
    cases = product(("finite", "iid"), SCENARIOS, BUDGETS)
    for (mode, scenario, budget), old, new in zip(cases, prior["rows"], report["rows"], strict=True):
        check((mode, scenario, budget) ==
              tuple(old[k] for k in ("mode", "scenario", "budget")) ==
              tuple(new[k] for k in ("mode", "scenario", "budget")))
        delayed, first = enumerate_policy(SCENARIOS[scenario], mode, budget)
        static, instant = Q(old["static"]), Q(old["adaptive"])
        check(static <= delayed <= instant)
        for key, value in (("static", static), ("immediate", instant), ("delayed", delayed),
                           ("retained_gain", delayed-static), ("delay_loss", instant-delayed)):
            check(new[key] == str(value))
        check(new["first"] == first)
        if budget <= 2 or (scenario == "known_equal" and mode == "iid"):
            check(delayed == static)
        stats[0] += delayed > static
        stats[1] += delayed < instant
    print("verified exact Run482 controls and literal hidden-stock/pending-outcome DP")
    print(f"32 matched rows; delayed improves on fixed={stats[0]}; delay loses versus immediate={stats[1]}")


if __name__ == "__main__":
    main()
